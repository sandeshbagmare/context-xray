"""Offline exact-label scoring and explicitly scoped quality comparisons.

The synthetic corpus is not evidence of real-world semantic accuracy. Line
ranges are one-based, inclusive, and source-specific; evidence order in a pair
does not matter. A duplicate prediction cannot reuse a consumed expected label.
"""

from __future__ import annotations

import hashlib
import json
import math
import tempfile
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from importlib.resources import as_file, files
from pathlib import Path, PurePosixPath
from typing import cast

from . import analyzers, capture
from .artifacts import reject_input_destination, validate_json_output, write_json
from .models import ANALYZERS, AnalysisConfig, Capture, Finding, Segment
from .tokens import COUNT_METHOD, count_text

_MAX_DATA_BYTES = 8 * 1024 * 1024
_SEGMENT_KINDS = {
    "system", "developer", "user", "assistant", "tool-output", "tool-schema",
    "instruction", "skill", "metadata", "opaque",
}
Span = tuple[str, int, int]
Label = tuple[str, tuple[Span, ...]]


def _object(value: object, name: str, keys: set[str] | None = None) -> dict[str, object]:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise ValueError(f"{name} must be an object with string keys")
    result = cast(dict[str, object], value)
    if keys is not None and result.keys() != keys:
        raise ValueError(f"{name} requires exactly {sorted(keys)}")
    return result


def _array(value: object, name: str, *, nonempty: bool = False) -> list[object]:
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(f"{name} must be {'a nonempty' if nonempty else 'an'} array")
    return cast(list[object], value)


def _string(value: object, name: str, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise ValueError(f"{name} must be a {'nonempty ' if not empty else ''}string")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{name} contains invalid Unicode") from error
    return value


def _integer(value: object, name: str, minimum: int = 1) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _number(value: object, name: str) -> int | float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite number, not a boolean")
    number = cast(int | float, value)
    if isinstance(number, float) and not math.isfinite(number):
        raise ValueError(f"{name} must be finite")
    return number


def _canonical(value: object) -> str:
    def validate(item: object, depth: int = 0) -> None:
        if depth > 64:
            raise ValueError("evaluation JSON exceeds depth limit")
        if type(item) is str:
            _string(item, "JSON string", empty=True)
            return
        if item is None or type(item) in (bool, int):
            return
        if type(item) is float and math.isfinite(item):
            return
        if type(item) is list:
            for child in cast(list[object], item):
                validate(child, depth + 1)
            return
        if type(item) is dict:
            for key, child in cast(dict[object, object], item).items():
                if type(key) is not str:
                    raise ValueError("evaluation JSON object keys must be strings")
                _string(key, "JSON key", empty=True)
                validate(child, depth + 1)
            return
        raise ValueError("data must contain only finite JSON values")

    validate(value)
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ValueError("data must contain only finite JSON values") from error


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _load_json(text: str) -> object:
    try:
        value: object = json.loads(text, object_pairs_hook=_unique_object)
    except (json.JSONDecodeError, RecursionError) as error:
        raise ValueError(f"invalid evaluation JSON: {error}") from error
    _canonical(value)
    return value


def _read_bytes(path: Path) -> bytes:
    with path.open("rb") as stream:
        contents = stream.read(_MAX_DATA_BYTES + 1)
    if len(contents) > _MAX_DATA_BYTES:
        raise ValueError("evaluation JSON exceeds 8 MiB limit")
    return contents


def _read_json(path: Path) -> object:
    try:
        return _load_json(_read_bytes(path).decode("utf-8"))
    except UnicodeError as error:
        raise ValueError("evaluation JSON must be UTF-8") from error


def _version(data: dict[str, object]) -> None:
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported evaluation schema_version")


def _relative_path(value: object) -> str:
    path = _string(value, "fixture path")
    parts = path.split("/")
    if (PurePosixPath(path).is_absolute() or "\\" in path or ":" in path
            or any(part in ("", ".", "..") or part.endswith((".", " ")) for part in parts)
            or any(ord(char) < 32 or char in '\"*?<>|' for char in path)
            or any(part.split(".")[0].upper() in {
                "CON", "PRN", "AUX", "NUL", "CLOCK$", "CONIN$", "CONOUT$",
                *(f"{prefix}{i}" for prefix in ("COM", "LPT") for i in "0123456789¹²³"),
            } for part in parts)):
        raise ValueError("fixture path must be an ordinary in-root relative path")
    return path


def _fixture_files(value: object) -> dict[str, str]:
    raw = _object(value, "files")
    result = {_relative_path(path): _string(text, "file text", empty=True)
              for path, text in raw.items()}
    if len({path.casefold() for path in result}) != len(result):
        raise ValueError("fixture files collide under case folding")
    folded = {path.casefold() for path in result}
    if any(str(parent).casefold() in folded for path in result
           for parent in PurePosixPath(path).parents if str(parent) != "."):
        raise ValueError("fixture file is also used as a parent directory")
    return result


def _write_fixture(root: Path, contents: dict[str, str]) -> None:
    for relative, text in contents.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))


def _span(data: object, segments: dict[str, Segment]) -> Span:
    raw = _object(data, "evidence span", {"source", "start_line", "end_line"})
    source = _string(raw["source"], "evidence source")
    start = _integer(raw["start_line"], "start_line")
    end = _integer(raw["end_line"], "end_line")
    if source not in segments:
        raise ValueError(f"unknown evidence source: {source}")
    segment = segments[source]
    limit = segment.start_line + max(1, len(segment.text.splitlines())) - 1
    if not segment.start_line <= start <= end <= limit:
        raise ValueError(f"out-of-bounds evidence span in {source}")
    return source, start, end


@dataclass(frozen=True)
class _Case:
    id: str
    split: str
    scope: str
    provenance: str
    assessed: tuple[str, ...]
    segments: tuple[Segment, ...]
    contents: dict[str, str]
    config: AnalysisConfig
    expected: tuple[Label, ...]


def _case(value: object) -> _Case:
    raw = _object(value, "case", {"id", "split", "scope", "provenance", "rationale",
                                       "assessed_analyzers", "segments", "files", "config",
                                       "expected", "sha256"})
    identifier = _string(raw["id"], "case id")
    split = _string(raw["split"], "split")
    scope = _string(raw["scope"], "scope")
    if split not in {"heldout", "development"} or scope not in {"supported", "semantic-challenge"}:
        raise ValueError("unknown case split or scope")
    _string(raw["rationale"], "label rationale")
    provenance = _object(raw["provenance"], "provenance", {"kind", "author", "date"})
    kind = _string(provenance["kind"], "provenance kind")
    if kind not in {"original-synthetic", "recorded-codex-request-redacted"}:
        raise ValueError("unknown case provenance")
    _string(provenance["author"], "author")
    _string(provenance["date"], "date")
    assessed = tuple(_string(item, "analyzer") for item in
                     _array(raw["assessed_analyzers"], "assessed_analyzers", nonempty=True))
    if len(set(assessed)) != len(assessed) or any(item not in ANALYZERS for item in assessed):
        raise ValueError("duplicate or unknown assessed analyzer")
    segments: list[Segment] = []
    for item in _array(raw["segments"], "segments", nonempty=True):
        segment = _object(item, "segment", {"id", "kind", "text", "source", "start_line"})
        segment_kind = _string(segment["kind"], "segment kind")
        if segment_kind not in _SEGMENT_KINDS:
            raise ValueError("unknown segment kind")
        segments.append(Segment(_string(segment["id"], "segment id"), segment_kind,
                                _string(segment["text"], "text", empty=True),
                                _string(segment["source"], "source"),
                                _integer(segment["start_line"], "segment start_line")))
    by_source = {segment.source: segment for segment in segments}
    if (len(by_source) != len(segments)
            or len({segment.id for segment in segments}) != len(segments)):
        raise ValueError("case segments require distinct IDs and source identities")
    config = _object(raw["config"], "config", {"tool_output_limit", "min_duplicate_chars"})
    options = AnalysisConfig(_integer(config["tool_output_limit"], "tool_output_limit"),
                             _integer(config["min_duplicate_chars"], "min_duplicate_chars"))
    expected: list[Label] = []
    for item in _array(raw["expected"], "expected"):
        label = _object(item, "expected label", {"analyzer", "evidence"})
        analyzer = _string(label["analyzer"], "expected analyzer")
        if analyzer not in assessed:
            raise ValueError("expected analyzer must be known and assessed")
        spans = tuple(sorted(_span(span, by_source) for span in
                             _array(label["evidence"], "evidence", nonempty=True)))
        if len(set(spans)) != len(spans):
            raise ValueError("finding evidence contains repeated identical locations")
        if (analyzer in {"duplicate", "contradiction"} and len(spans) != 2
                or analyzer in {"stale-reference", "oversized-output", "prompt-quality"}
                and len(spans) != 1 or analyzer == "routing" and len(spans) not in (1, 2)):
            raise ValueError("expected label has the wrong number of evidence locations")
        expected.append((analyzer, spans))
    if len(set(expected)) != len(expected):
        raise ValueError("duplicate expected finding labels")
    contents = _fixture_files(raw["files"])
    original_hash = _string(raw["sha256"], "case hash")
    actual_hash = _digest({key: item for key, item in raw.items() if key != "sha256"})
    if original_hash != actual_hash:
        raise ValueError(f"case hash fingerprint mismatch: {identifier}")
    return _Case(identifier, split, scope, kind, assessed, tuple(segments), contents,
                 options, tuple(expected))


def _prediction(finding: Finding, segments: dict[str, Segment]) -> Label:
    if not isinstance(finding, Finding) or finding.analyzer not in ANALYZERS or not finding.evidence:
        raise ValueError("analyzer emitted a malformed finding")
    spans: list[Span] = []
    for evidence in finding.evidence:
        span = _span({"source": evidence.source, "start_line": evidence.start_line,
                      "end_line": evidence.end_line}, segments)
        source, start, end = span
        segment = segments[source]
        lines = segment.text.splitlines(keepends=True)
        literal = "".join(lines[start - segment.start_line:end - segment.start_line + 1])
        if evidence.text.rstrip("\r\n") != literal.rstrip("\r\n"):
            raise ValueError("analyzer evidence text does not match its source span")
        spans.append(span)
    return finding.analyzer, tuple(sorted(spans))


def _score(expected: list[Label], predicted: list[Label]) -> dict[str, int]:
    labels, guesses = Counter(expected), Counter(predicted)
    tp = sum((labels & guesses).values())
    return {"tp": tp, "fp": len(predicted) - tp, "fn": len(expected) - tp}


def _label_json(label: Label) -> dict[str, object]:
    return {"analyzer": label[0], "evidence": [
        {"source": source, "start_line": start, "end_line": end}
        for source, start, end in label[1]]}


def _metrics(rows: list[dict[str, object]], analyzer: str) -> dict[str, object]:
    scored = [cast(dict[str, object], row["scores"])[analyzer] for row in rows]
    stats = [cast(dict[str, int], score) for score in scored]
    tp, fp, fn = (sum(score[key] for score in stats) for key in ("tp", "fp", "fn"))
    positives = sum(score["tp"] + score["fn"] > 0 for score in stats)
    no_findings = sum(score["tp"] + score["fn"] > 0 and score["tp"] + score["fp"] == 0
                      for score in stats)
    abstentions = sum(analyzer in cast(list[str], row["abstained_analyzers"]) for row in rows)
    return {
        "tp": tp, "fp": fp, "fn": fn, "support": tp + fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "case_count": len(rows), "positive_cases": positives,
        "negative_cases": len(rows) - positives, "no_finding_positive_cases": no_findings,
        "explicit_abstention_cases": abstentions,
        "declared_semantic_challenges": sum(row["scope"] == "semantic-challenge" for row in rows),
        "semantic_challenge_fn": sum(score["fn"] for row, score in zip(rows, stats, strict=True)
                                     if row["scope"] == "semantic-challenge"),
        "coverage": {"executed_cases": len(rows), "assessed_cases": len(rows),
                     "execution_ratio": 1.0 if rows else None,
                     "decision_cases": len(rows) - abstentions,
                     "decision_ratio": (len(rows) - abstentions) / len(rows) if rows else None},
    }


def evaluate(cases_path: Path) -> dict[str, object]:
    """Validate, then score the complete published corpus without model calls.

    Invalid cases or analyzer failures raise ValueError; neither is a negative
    decision. Only explicitly assessed analyzers enter that case's denominator.
    """
    contents = _read_bytes(cases_path)
    try:
        loaded = _load_json(contents.decode("utf-8"))
    except UnicodeError as error:
        raise ValueError("evaluation JSON must be UTF-8") from error
    data = _object(loaded, "dataset", {"schema_version", "name", "freeze", "cases"})
    _version(data)
    name = _string(data["name"], "dataset name")
    freeze = _object(data["freeze"], "freeze", {"date", "author", "before_analyzer_source_inspection",
                                                  "adjudications"})
    _string(freeze["date"], "freeze date")
    _string(freeze["author"], "freeze author")
    if type(freeze["before_analyzer_source_inspection"]) is not bool:
        raise ValueError("freeze independence declaration must be boolean")
    for item in _array(freeze["adjudications"], "adjudications"):
        record = _object(item, "adjudication", {"case_id", "date", "reason", "original_case_sha256",
                                               "corrected_case_sha256", "original_expected",
                                               "corrected_expected", "input_unchanged"})
        for key in ("case_id", "date", "reason", "original_case_sha256", "corrected_case_sha256"):
            _string(record[key], f"adjudication {key}")
        for key in ("original_expected", "corrected_expected"):
            for label in _array(record[key], f"adjudication {key}"):
                raw_label = _object(label, "adjudicated label", {"analyzer", "evidence"})
                if _string(raw_label["analyzer"], "adjudicated analyzer") not in ANALYZERS:
                    raise ValueError("unknown adjudicated analyzer")
                for evidence in _array(raw_label["evidence"], "adjudicated evidence", nonempty=True):
                    span = _object(evidence, "adjudicated span", {"source", "start_line", "end_line"})
                    _string(span["source"], "adjudicated source")
                    if _integer(span["start_line"], "start_line") > _integer(span["end_line"], "end_line"):
                        raise ValueError("unordered adjudicated evidence")
        if record["input_unchanged"] is not True:
            raise ValueError("label adjudication must retain exact frozen input")
    cases = [_case(item) for item in _array(data["cases"], "cases", nonempty=True)]
    if len({case.id for case in cases}) != len(cases):
        raise ValueError("duplicate case IDs")
    rows: list[dict[str, object]] = []
    for case in cases:
        with tempfile.TemporaryDirectory(prefix="context-xray-eval-") as directory:
            root = Path(directory)
            _write_fixture(root, case.contents)
            observed = Capture("synthetic-evaluation", "inventory", case.segments,
                               ("Synthetic case; not model input or removal-safety evidence.",))
            try:
                findings = analyzers.analyze(observed, root, case.config)
            except Exception as error:
                raise ValueError(f"analyzer execution failed for {case.id}: {error}") from error
        by_source = {segment.source: segment for segment in case.segments}
        predicted: list[Label] = []
        abstained: set[str] = set()
        for finding in findings:
            label = _prediction(finding, by_source)
            if finding.analyzer not in case.assessed:
                continue
            if finding.method == "metadata_unsupported":
                abstained.add(finding.analyzer)
            else:
                predicted.append(label)
        scores: dict[str, object] = {}
        for analyzer in case.assessed:
            scores[analyzer] = _score([item for item in case.expected if item[0] == analyzer],
                                      [item for item in predicted if item[0] == analyzer])
        rows.append({"id": case.id, "split": case.split, "scope": case.scope,
                     "status": "completed", "assessed_analyzers": list(case.assessed),
                     "expected": [_label_json(item) for item in case.expected],
                     "predicted": [_label_json(item) for item in predicted],
                     "abstained_analyzers": sorted(abstained), "scores": scores})
    by_split: dict[str, object] = {}
    for split in sorted({case.split for case in cases}):
        split_rows = [row for row in rows if row["split"] == split]
        metrics: dict[str, object] = {}
        for analyzer in ANALYZERS:
            applicable = [row for row in split_rows if analyzer in
                          cast(list[str], row["assessed_analyzers"])]
            metrics[analyzer] = {**_metrics(applicable, analyzer), "by_scope": {
                scope: _metrics([row for row in applicable if row["scope"] == scope], analyzer)
                for scope in ("supported", "semantic-challenge")}}
        by_split[split] = {"analyzers": metrics, "cases": split_rows}
    return {
        "schema_version": 1,
        "dataset": {"name": name, "sha256": hashlib.sha256(contents).hexdigest(),
                    "case_count": len(cases), "freeze": freeze,
                    "provenance_counts": dict(Counter(case.provenance for case in cases))},
        "analyzer_version": analyzers.ANALYZER_VERSION,
        "count_method": COUNT_METHOD,
        "config_fingerprints": sorted({_digest({"tool_output_limit": case.config.tool_output_limit,
                                                  "min_duplicate_chars": case.config.min_duplicate_chars})
                                        for case in cases}),
        "by_split": by_split,
        "limitations": [
            "Original synthetic cases do not establish real-world semantic accuracy.",
            "Exact source and inclusive line spans must match one-to-one; order within pairs is ignored.",
            "Every expected positive remains in recall, including unsupported semantic challenges.",
            "Only assessed categories are scored per case; no aggregate accuracy is reported.",
            "Explicit metadata_unsupported findings are abstentions; absent findings alone do not explain abstention.",
            "Observation labels do not authorize edits or establish quality-preserving removal.",
        ],
    }


def _asset(name: str, output: Path) -> object:
    repository = Path(__file__).resolve().parents[2] / "benchmarks" / "fixtures" / name
    if repository.is_file():
        reject_input_destination(repository, output)
        return _read_json(repository)
    resource = files("context_xray").joinpath("resources", "benchmarks", "fixtures", name)
    with as_file(resource) as source:
        reject_input_destination(source, output)
        return _read_json(source)


def _capture_counts(observed: Capture, findings: tuple[Finding, ...]) -> dict[str, object]:
    return {"counted_utf8_bytes": sum(len(item.text.encode("utf-8")) for item in observed.segments),
            "estimated_tokens": sum(count_text(item.text) for item in observed.segments),
            "findings_by_analyzer": {name: sum(item.analyzer == name for item in findings)
                                     for name in ANALYZERS}}


def benchmark(output: Path) -> dict[str, object]:
    """Apply explicitly selected proposals only to isolated synthetic project copies."""
    from . import changes

    validate_json_output(output)
    started = time.perf_counter()
    fixture = _object(_asset("synthetic-projects.json", output), "benchmark fixture",
                      {"schema_version", "provenance", "projects"})
    _version(fixture)
    projects = _object(fixture["projects"], "projects")
    rows: list[dict[str, object]] = []
    for identifier, raw_contents in projects.items():
        contents = _fixture_files(raw_contents)
        with tempfile.TemporaryDirectory(prefix="context-xray-benchmark-") as directory:
            root = Path(directory)
            _write_fixture(root, contents)
            before_capture = capture.inventory(root)
            before_findings = analyzers.analyze(before_capture, root)
            proposals = changes.propose(root, before_capture, before_findings)
            selected = tuple(proposal.id for proposal in proposals)
            before = _capture_counts(before_capture, before_findings)
            before_bytes = sum((root / path).stat().st_size for path in contents)
            applied = changes.apply_selected(root, proposals, selected)
            after_capture = capture.inventory(root)
            after_findings = analyzers.analyze(after_capture, root)
            after = _capture_counts(after_capture, after_findings)
            after_bytes = sum((root / path).stat().st_size for path in contents)
            rows.append({
                "id": identifier, "before": before, "after": after,
                "potential_estimated_tokens_saved": sum(item.estimated_tokens_saved for item in proposals),
                "applied_estimated_tokens_saved": cast(int, before["estimated_tokens"])
                                                  - cast(int, after["estimated_tokens"]),
                "applied_file_bytes_saved": before_bytes - after_bytes,
                "selected_proposal_ids": list(selected), "applied_proposal_ids": list(selected),
                "applied_paths": list(applied),
                "quality_status": "not_measured", "provider_dollar_savings": None,
            })
    recorded: dict[str, object] | None = None
    try:
        request = _asset("codex-0.172.0-redacted-request.json", output)
    except FileNotFoundError:
        pass
    else:
        imported = capture.parse_request(request, "codex")
        recorded = {"provenance": "recorded-codex-request-redacted",
                    "source": "R01-CODEX-LOCAL-REQUEST, codex-cli 0.172.0, 2026-11-29",
                    "provider": "local scripted provider; no real model",
                    "transformations": ["Identical redacted message IDs disambiguated by input index in derived fixture."],
                    "count_scope": "redacted imported text only; original request costs unknown",
                    "counts": _capture_counts(imported, analyzers.analyze(imported)),
                    "limitations": list(imported.limitations)}
    result: dict[str, object] = {
        "schema_version": 1, "count_method": COUNT_METHOD,
        "fixture_sha256": _digest(fixture), "provenance": fixture["provenance"],
        "projects": rows, "recorded_request": recorded,
        "elapsed_seconds": time.perf_counter() - started,
        "model_calls": 0, "injected_skill_catalog_estimated_tokens": 0,
        "measured_request_token_savings": None, "provider_dollar_savings": None,
        "quality_status": "not_measured", "net_cost_savings": None,
        "limitations": [
            "Observed local file/text reductions are UTF-8-bytes/4 estimates, never provider usage.",
            "Selections apply only to disposable synthetic copies; original fixtures are unchanged.",
            "Zero model calls and zero default injected skills do not establish positive net savings.",
            "No answer-quality experiment, provider billing, original unredacted request usage, or inference savings measured.",
        ],
    }
    write_json(output, result)
    return result


@dataclass(frozen=True)
class _Quality:
    evaluator: dict[str, object]
    generation: dict[str, object]
    metrics: dict[str, object]
    rows: dict[str, dict[str, object]]


def _quality(value: object) -> _Quality:
    data = _object(value, "quality artifact", {"schema_version", "evaluator", "generation",
                                               "metrics", "results"})
    _version(data)
    evaluator = _object(data["evaluator"], "evaluator", {"id", "version"})
    for key in ("id", "version"):
        _string(evaluator[key], f"evaluator {key}")
    generation = _object(data["generation"], "generation", {"model", "settings"})
    _string(generation["model"], "model")
    _object(generation["settings"], "generation settings")
    _canonical(generation)
    metrics = _object(data["metrics"], "metrics")
    if not metrics:
        raise ValueError("quality metrics must not be empty")
    for name, item in metrics.items():
        _string(name, "metric name")
        definition = _object(item, "metric definition", {"method", "version", "scope", "higher_is_better"})
        _string(definition["method"], "metric method")
        _string(definition["version"], "metric version")
        if _string(definition["scope"], "metric scope") not in {"format", "task-reference", "external-judgment"}:
            raise ValueError("metric scope must be format, task-reference or external-judgment")
        if definition["higher_is_better"] is not True:
            raise ValueError("only explicit higher_is_better=true metrics are supported")
    rows: dict[str, dict[str, object]] = {}
    for item in _array(data["results"], "quality results", nonempty=True):
        row = _object(item, "quality result", {"prompt_id", "prompt", "output", "metrics"})
        identifier = _string(row["prompt_id"], "prompt_id")
        if identifier != identifier.strip() or identifier in rows:
            raise ValueError("quality prompt IDs must be unique and have no boundary whitespace")
        _string(row["prompt"], "prompt")
        _string(row["output"], "output", empty=True)
        scores = _object(row["metrics"], "result metrics", set(metrics))
        for metric, score in scores.items():
            _number(score, f"metric {metric}")
        rows[identifier] = row
    return _Quality(evaluator, generation, metrics, rows)


def compare_quality(baseline: object, candidate: object,
                    tolerance: float = 0.0) -> dict[str, object]:
    """Compare declared paired measurements; never infer global semantic quality.

    A tolerance applies independently to every prompt/metric. Missing artifacts
    are unverified; malformed or incomparable artifacts raise ValueError.
    """
    allowed = _number(tolerance, "tolerance")
    if allowed < 0:
        raise ValueError("tolerance must be nonnegative")
    if baseline is None or candidate is None:
        return {"schema_version": 1, "status": "unverified", "passed": None,
                "overall_quality": "not_measured", "reason": "Both paired artifacts are required.",
                "tolerance": allowed, "comparisons": []}
    before, after = _quality(baseline), _quality(candidate)
    for name, old, new in (("evaluator", before.evaluator, after.evaluator),
                           ("generation", before.generation, after.generation),
                           ("metrics", before.metrics, after.metrics)):
        if _canonical(old) != _canonical(new):
            raise ValueError(f"quality artifacts have mismatched {name}")
    if before.rows.keys() != after.rows.keys():
        raise ValueError("quality artifacts must have identical prompt IDs")
    comparisons: list[dict[str, object]] = []
    for identifier in sorted(before.rows):
        old_row, new_row = before.rows[identifier], after.rows[identifier]
        if old_row["prompt"] != new_row["prompt"]:
            raise ValueError(f"quality prompt text differs: {identifier}")
        old_scores, new_scores = _object(old_row["metrics"], "metrics"), _object(new_row["metrics"], "metrics")
        for metric in sorted(before.metrics):
            old_score = _number(old_scores[metric], "baseline score")
            new_score = _number(new_scores[metric], "candidate score")
            exact_delta = Fraction(new_score) - Fraction(old_score)
            try:
                delta = exact_delta.numerator if exact_delta.denominator == 1 else float(exact_delta)
            except OverflowError as error:
                raise ValueError("quality score difference must be finite") from error
            if isinstance(delta, float) and not math.isfinite(delta):
                raise ValueError("quality score difference must be finite")
            comparisons.append({"prompt_id": identifier, "metric": metric,
                                "scope": _object(before.metrics[metric], "metric")["scope"],
                                "baseline": old_score, "candidate": new_score, "delta": delta,
                                "tolerance": allowed, "passed": exact_delta >= -Fraction(allowed)})
    passed = all(item["passed"] is True for item in comparisons)
    return {"schema_version": 1, "status": "passed" if passed else "regressed",
            "passed": passed, "tolerance": allowed, "comparisons": comparisons,
            "overall_quality": "not_measured",
            "baseline_sha256": _digest(baseline), "candidate_sha256": _digest(candidate),
            "limitations": ["Only declared paired metrics were compared; external judgments are not independently verified.",
                            "Format compliance and reference checks do not establish overall semantic equivalence."]}
