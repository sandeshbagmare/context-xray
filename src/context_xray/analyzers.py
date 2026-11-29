"""Bounded offline observations; semantic candidates are explicitly experimental.

Paragraph identity preserves internal line endings and whitespace, excluding only
the paragraph's terminal newline. Three repetitions yield first-to-second and
first-to-third pairs. Observation never establishes that removal is safe.
Contradiction grammar is limited to unconditional Always/Never and You must[/not]
with identical actions inside one segment and heading scope, reporting the first
opposed pair for each action/scope. Unsupported syntax,
cross-segment authority and intent drift are not inferred.

Skill metadata accepts a documented YAML subset: plain or quoted scalar keys,
and literal/folded description blocks without explicit indentation indicators.
Other YAML produces a parsing limitation rather than an invalid-skill assertion.
References support inline Markdown relative paths, percent decoding and fragments;
outside-root paths and unsupported syntax are not checked or fetched.
"""

from __future__ import annotations

import hashlib
import json
import ntpath
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .models import AnalysisConfig, Capture, Evidence, Finding, Segment
from .tokens import COUNT_METHOD, count_text

ANALYZER_VERSION = "1"
ANALYZERS = (
    "duplicate",
    "contradiction",
    "stale-reference",
    "oversized-output",
    "routing",
    "prompt-quality",
)
_INSTRUCTIONS = {"system", "developer", "user", "instruction", "skill"}
_SKILLS_SOURCE = "https://agentskills.io/specification"
_SCOPE_SOURCE = "https://arxiv.org/abs/2502.05793"
_LOCAL = "local-experiment:tests/test_analyzers.py"
_LINK = re.compile(r"\[[^\]\n]*\]\((<[^>\n]+>|[^\s)\n]+)(?:\s+[\"'][^\n)]*)?\)")
_CONDITION = re.compile(
    r"\b(if|unless|when|whenever|except|before|after|during|until|without|while|once|"
    r"provided|sometimes|usually|example|optional)\b",
    re.IGNORECASE,
)
_MODAL = re.compile(r"^(Always|Never|You must not|You must)\s+(.+?)[.!]?$", re.IGNORECASE)
_FIELD = re.compile(
    r"^(?:required\s+)?(task|goal|objective|output(?: format)?|constraints|success criteria)"
    r"\s*:\s*(.*?)\s*$",
    re.IGNORECASE,
)
_PLACEHOLDER = re.compile(r"^(?:TODO|TBD|FIXME|<[^<>]+>|\{\{[^{}]+\}\})?[.!]?$", re.IGNORECASE)


@dataclass(frozen=True)
class _Reference:
    evidence: Evidence
    path: str
    state: str


@dataclass(frozen=True)
class _Skill:
    segment: Segment
    name: str
    description: str
    evidence: Evidence
    unsupported: str = ""


def _finding(
    analyzer: str,
    method: str,
    message: str,
    evidence: tuple[Evidence, ...],
    *,
    severity: str = "low",
    confidence: str = "high",
    experimental: bool = False,
    sources: tuple[str, ...] = (_LOCAL,),
) -> Finding:
    identity = json.dumps(
        [ANALYZER_VERSION, analyzer, method, message, [asdict(e) for e in evidence]],
        sort_keys=True,
        ensure_ascii=True,
        separators=(",", ":"),
    )
    identifier = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
    return Finding(
        identifier,
        analyzer,
        severity,
        confidence,
        method,
        message,
        evidence,
        sources,
        experimental,
    )


def _whole(segment: Segment) -> Evidence:
    return Evidence(
        segment.source,
        segment.start_line,
        segment.start_line + max(1, len(segment.text.splitlines())) - 1,
        segment.text,
    )


def _evidence(segment: Segment, index: int, text: str, length: int = 1) -> Evidence:
    return Evidence(
        segment.source,
        segment.start_line + index,
        segment.start_line + index + length - 1,
        text,
    )


def _paragraphs(segment: Segment) -> tuple[Evidence, ...]:
    result: list[Evidence] = []
    lines = segment.text.splitlines(keepends=True)
    begin = 0
    for index in range(len(lines) + 1):
        if index == len(lines) or not lines[index].strip():
            if begin < index:
                text = "".join(lines[begin:index]).rstrip("\r\n")
                result.append(_evidence(segment, begin, text, index - begin))
            begin = index + 1
    return tuple(result)


def _active_lines(
    segment: Segment, *, lines: list[str] | None = None
) -> tuple[tuple[int, str, tuple[int, ...]], ...]:
    """Plain instruction lines with heading scope; examples/quotes/code abstain."""
    result: list[tuple[int, str, tuple[int, ...]]] = []
    headings: list[tuple[int, int, bool]] = []
    fence = ""
    example = False
    quote = False
    comment = False
    for index, original in enumerate(segment.text.splitlines() if lines is None else lines):
        line = original.strip()
        if comment or "<!--" in line:
            comment = "-->" not in line
            continue
        if not line:
            quote = False
        if line.startswith(">"):
            quote = True
        if quote:
            continue
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif (
                marker[1][0] == fence[0]
                and len(marker[1]) >= len(fence)
                and not line[len(marker[1]) :].strip()
            ):
                fence = ""
            continue
        if fence or line.startswith(">") or original.startswith(("    ", "\t")):
            continue
        heading = re.match(r"^(#{1,6})\s+(.+)", line)
        if heading:
            level = len(heading[1])
            headings = [item for item in headings if item[0] < level]
            headings.append(
                (
                    level,
                    index,
                    bool(
                        re.search(
                            r"\b(example|examples|sample|samples|quotation|quoted|archive|archived)\b",
                            heading[2],
                            re.IGNORECASE,
                        )
                    ),
                )
            )
            example = False
            continue
        if not line:
            example = False
            continue
        if (
            re.search(r"\b(example|examples|sample|samples|quotation)\s*:", line, re.IGNORECASE)
            or (line.endswith(":") and _FIELD.fullmatch(line) is None)
            or (_CONDITION.search(line) and _MODAL.fullmatch(line) is None)
        ):
            example = True
            continue
        if example or any(item[2] for item in headings):
            continue
        result.append((index, original, tuple(item[1] for item in headings)))
    return tuple(result)


def _duplicates(capture: Capture, config: AnalysisConfig) -> list[Finding]:
    first: dict[str, Evidence] = {}
    result: list[Finding] = []
    for segment in capture.segments:
        for evidence in _paragraphs(segment):
            if len(evidence.text) < config.min_duplicate_chars:
                continue
            if not re.search(r"\w", evidence.text):
                continue
            previous = first.get(evidence.text)
            if previous is None:
                first[evidence.text] = evidence
            else:
                result.append(
                    _finding(
                        "duplicate",
                        "exact_bytes",
                        "Exact repeated paragraph; scope and removal safety "
                        "require separate review.",
                        (previous, evidence),
                    )
                )
    return result


def _contradictions(segment: Segment) -> list[Finding]:
    if segment.kind not in _INSTRUCTIONS:
        return []
    rules: dict[tuple[tuple[int, ...], str], tuple[bool, Evidence]] = {}
    reported: set[tuple[tuple[int, ...], str]] = set()
    result: list[Finding] = []
    for index, text, scope in _active_lines(segment):
        line = re.sub(r"^(?:[-*+]\s+|\d+[.)]\s+)", "", text.strip())
        match = _MODAL.fullmatch(line)
        if match is None:
            continue
        action = match[2].rstrip(".!").strip()
        if (
            _CONDITION.search(action)
            or re.search(r"[\"'`‘’“”,;:?!]", action)
            or len(re.findall(r"\b\w+\b", action)) > 12
        ):
            continue
        positive = match[1].casefold() in {"always", "you must"}
        key = (scope, " ".join(action.casefold().split()))
        evidence = _evidence(segment, index, text)
        previous = rules.get(key)
        if previous is not None and key not in reported:
            old_positive, old_evidence = previous
            if old_positive != positive:
                reported.add(key)
                result.append(
                    _finding(
                        "contradiction",
                        "lexical_opposition_candidate",
                        "Explicit modal opposition candidate in one segment and heading scope; "
                        "authority, intent and semantic compatibility remain unverified.",
                        (old_evidence, evidence),
                        severity="medium",
                        confidence="low",
                        experimental=True,
                        sources=(_SCOPE_SOURCE, _LOCAL),
                    )
                )
        rules.setdefault(key, (positive, evidence))
    return result


def _reference_target(raw: str, source: str, root: Path | None) -> tuple[str, str]:
    if root is None:
        return raw, "unchecked"
    try:
        parsed = urlsplit(raw.removeprefix("<").removesuffix(">"))
        if parsed.scheme or parsed.netloc or not parsed.path:
            return raw, "excluded"
        if re.search(r"%(?![0-9a-fA-F]{2})", parsed.path):
            return raw, "unsupported"
        decoded = unquote(parsed.path, errors="strict")
        if (
            "\x00" in decoded
            or "\\" in decoded
            or ntpath.splitdrive(decoded)[0]
            or decoded.startswith("/")
            or any(c in decoded for c in "<>|?*")
        ):
            return raw, "excluded"
        project = root.resolve()
        if source.startswith("#/"):
            base = project
        else:
            if ntpath.splitdrive(source)[0] or source.startswith(("/", "\\")) or "\\" in source:
                return raw, "excluded"
            origin = (project / source).resolve()
            if not origin.is_relative_to(project):
                return raw, "excluded"
            base = origin.parent
        target = (base / decoded).resolve()
        if not target.is_relative_to(project):
            return raw, "excluded"
        relative = target.relative_to(project).as_posix()
        return relative, "exists" if target.exists() else "missing"
    except (ValueError, OSError, RuntimeError, UnicodeError):
        return raw, "unsupported"


def _references(capture: Capture, root: Path | None) -> tuple[_Reference, ...]:
    result: list[_Reference] = []
    for segment in capture.segments:
        for index, text, _ in _active_lines(segment):
            if "`" in text:
                continue
            for match in _LINK.finditer(text):
                if (match.start() and text[match.start() - 1] == "\\") or (
                    "(" in match[1] and not match[1].startswith("<")
                ):
                    continue
                target, state = _reference_target(match[1], segment.source, root)
                result.append(_Reference(_evidence(segment, index, text), target, state))
    return tuple(result)


def reference_dependencies(
    capture: Capture, root: Path | None = None
) -> tuple[tuple[str, str], ...]:
    """Filesystem state used by the cache; no target content is read."""
    return tuple(
        sorted({(reference.path, reference.state) for reference in _references(capture, root)})
    )


def _scalar(value: str) -> str | None:
    value = value.strip()
    if not value:
        return ""
    if value.startswith("#"):
        return ""
    if value.startswith("'"):
        if re.fullmatch(r"'(?:[^']|'')*'", value) is None:
            return None
        return value[1:-1].replace("''", "'")
    if value.startswith('"'):
        try:
            decoded: object = json.loads(value)
            return decoded if isinstance(decoded, str) else None
        except ValueError:
            return None
    if value[0] in "&*!{}[]|>" or "\t" in value:
        return None
    if (
        value.casefold() in {"null", "true", "false", "yes", "no", "on", "off", "~"}
        or re.match(r"^[+-]?(?:\d|\.\d)", value)
        or ": " in value
    ):
        return None
    return re.split(r"\s+#", value, maxsplit=1)[0].strip()


def _skill(segment: Segment) -> _Skill:
    lines = segment.text.splitlines(keepends=True)
    whole = _whole(segment)
    if not lines or lines[0].strip().lstrip("\ufeff") != "---":
        return _Skill(segment, "", "", whole)
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"), None)
    if end is None:
        return _Skill(segment, "", "", whole, "unterminated frontmatter")
    values: dict[str, str] = {}
    description_evidence = whole
    index = 1
    while index < end:
        text = lines[index].rstrip("\r\n")
        if not text.strip() or text.lstrip().startswith("#"):
            index += 1
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*):[ \t]*(.*)", text)
        if match is None or match[1] in values:
            return _Skill(segment, "", "", whole, "nested, duplicate or complex metadata")
        key, raw = match[1], match[2]
        begin = index
        if raw in {"|", ">", "|-", ">-", "|+", ">+"}:
            index += 1
            block: list[str] = []
            while index < end and (not lines[index].strip() or lines[index].startswith(" ")):
                if lines[index].startswith("\t"):
                    return _Skill(segment, "", "", whole, "tab-indented metadata")
                block.append(lines[index].rstrip("\r\n"))
                index += 1
            nonempty = [line for line in block if line.strip()]
            indent = min((len(line) - len(line.lstrip(" ")) for line in nonempty), default=0)
            pieces = [line[indent:] if line.strip() else "" for line in block]
            value = (" ".join(pieces) if raw.startswith(">") else "\n".join(pieces)).strip()
        else:
            scalar = _scalar(raw)
            if scalar is None:
                return _Skill(segment, "", "", whole, "complex scalar, anchor or tag")
            value = scalar
            index += 1
        values[key] = value
        if key == "description":
            description_evidence = _evidence(
                segment,
                begin,
                "".join(lines[begin:index]).rstrip("\r\n"),
                index - begin,
            )
    return _Skill(
        segment,
        values.get("name", ""),
        values.get("description", ""),
        description_evidence,
    )


def _routing(capture: Capture) -> list[Finding]:
    result: list[Finding] = []
    descriptions: dict[str, _Skill] = {}
    for segment in capture.segments:
        if segment.kind != "skill":
            continue
        skill = _skill(segment)
        if skill.unsupported:
            result.append(
                _finding(
                    "routing",
                    "metadata_unsupported",
                    "Skill metadata check abstained: unsupported "
                    f"YAML subset ({skill.unsupported}); full YAML/spec validation is unavailable.",
                    (skill.evidence,),
                    severity="info",
                    sources=(_SKILLS_SOURCE, _LOCAL),
                )
            )
            continue
        missing = [
            name
            for name, value in (
                ("name", skill.name),
                ("description", skill.description),
            )
            if not value.strip()
        ]
        if missing:
            result.append(
                _finding(
                    "routing",
                    "metadata_schema",
                    "Required skill metadata missing or empty: "
                    + ", ".join(missing)
                    + ". Only the declared YAML subset is checked.",
                    (skill.evidence,),
                    sources=(_SKILLS_SOURCE, _LOCAL),
                )
            )
            continue
        normalized = " ".join(skill.description.casefold().split())
        previous = descriptions.get(normalized)
        if previous:
            result.append(
                _finding(
                    "routing",
                    "identical_description_candidate",
                    "Skill descriptions are identical "
                    "after whitespace folding and case folding; routing ambiguity is an unmeasured "
                    "candidate, and aliases may be intentional.",
                    (previous.evidence, skill.evidence),
                    confidence="medium",
                    experimental=True,
                    sources=(_SKILLS_SOURCE, _LOCAL),
                )
            )
        else:
            descriptions[normalized] = skill
    return result


def _prompt_quality(segment: Segment) -> list[Finding]:
    if segment.kind not in _INSTRUCTIONS:
        return []
    result: list[Finding] = []
    lines = segment.text.splitlines()
    following_index = 0
    for index, text, _ in _active_lines(segment, lines=lines):
        match = _FIELD.fullmatch(text.strip())
        if match and _PLACEHOLDER.fullmatch(match[2]):
            if not match[2]:
                # Active indices increase, so each raw lookahead line is visited at most once.
                following_index = max(following_index, index + 1)
                while following_index < len(lines) and not lines[following_index].strip():
                    following_index += 1
                following = lines[following_index].strip() if following_index < len(lines) else ""
                if following and not (_FIELD.fullmatch(following) or following.startswith("#")):
                    continue
            result.append(
                _finding(
                    "prompt-quality",
                    "structural_placeholder",
                    "Incomplete declared "
                    f"{match[1]} field: structural advisory only; intent and downstream quality "
                    "are unverified.",
                    (_evidence(segment, index, text),),
                    confidence="medium",
                    experimental=True,
                )
            )
    return result


def analyze(
    capture: Capture, root: Path | None = None, config: AnalysisConfig | None = None
) -> tuple[Finding, ...]:
    """Analyze only captured text and explicitly rooted reference existence offline."""
    options = config if config is not None else AnalysisConfig()
    result = _duplicates(capture, options)
    for segment in capture.segments:
        result.extend(_contradictions(segment))
        result.extend(_prompt_quality(segment))
        if segment.kind == "tool-output":
            count = count_text(segment.text)
            if count > options.tool_output_limit:
                result.append(
                    _finding(
                        "oversized-output",
                        "size_policy",
                        f"Captured tool text estimate {count} "
                        f"({COUNT_METHOD}) exceeds configured limit {options.tool_output_limit}; "
                        "this policy does not establish model harm or count unavailable media.",
                        (_whole(segment),),
                    )
                )
    for reference in _references(capture, root):
        if reference.state == "missing":
            result.append(
                _finding(
                    "stale-reference",
                    "reference_exists",
                    f"Missing local reference target: "
                    f"{reference.path}. File existence does not establish content freshness.",
                    (reference.evidence,),
                )
            )
    result.extend(_routing(capture))
    return tuple({finding.id: finding for finding in result}.values())
