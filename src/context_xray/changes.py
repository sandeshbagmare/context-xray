"""Explicit edits for a stable workspace, with recoverable-failure rollback.

Path preflight and repeated stale checks do not provide a portable defence against
hostile concurrent filesystem mutation. Replacements are not a multi-file atomic
transaction. Original backups remain beside each changed file.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import unicodedata
from dataclasses import asdict, dataclass, fields
from pathlib import Path, PureWindowsPath

from context_xray.capture import instruction_paths, is_instruction_path
from context_xray.models import Capture, Finding, Proposal
from context_xray.tokens import count_text

MAX_FILE_BYTES = 1024 * 1024
MAX_PROPOSALS = 1000
MAX_PROPOSAL_TEXT_BYTES = 16 * 1024 * 1024
_SHA256 = re.compile(r"[a-f0-9]{64}\Z")
_IMPERATIVE = re.compile(
    r"(?:always|never|use|do|keep|run|write|avoid|ensure|prefer|treat|return|read|"
    r"check|validate|reject|require|preserve|allow|include|remove|limit|store)\b",
    re.IGNORECASE,
)
_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    "CLOCK$",
    "CONIN$",
    "CONOUT$",
    *(f"{prefix}{number}" for prefix in ("COM", "LPT") for number in "123456789¹²³"),
}
_RATIONALE = "Remove adjacent identical plain instruction paragraphs within the same scope."


def proposal_from_dict(data: object) -> Proposal:
    """Validate an external proposal without treating its text as edit authority."""
    expected = {field.name for field in fields(Proposal)}
    if not isinstance(data, dict) or set(data) != expected:
        raise ValueError("Proposal must contain exactly the version-1 proposal fields")
    values: dict[str, str] = {}
    for key in expected - {"estimated_tokens_saved"}:
        value = data[key]
        if not isinstance(value, str):
            raise ValueError(f"Invalid proposal field: {key}")  # noqa: TRY004 - invalid JSON schema
        try:
            size = len(value.encode("utf-8"))
        except UnicodeEncodeError as exc:
            raise ValueError("Proposal text must be valid UTF-8") from exc
        limit = MAX_FILE_BYTES if key in {"before", "after"} else 4096
        if size > limit or (key not in {"before", "after"} and not value.strip()):
            raise ValueError(f"Invalid or oversized proposal {key}")
        values[key] = value
    savings = data["estimated_tokens_saved"]
    if type(savings) is not int or not 0 <= savings <= MAX_FILE_BYTES:
        raise ValueError("Proposal savings must be a bounded nonnegative integer")
    if _SHA256.fullmatch(values["original_sha256"]) is None:
        raise ValueError("Proposal original_sha256 must be a lowercase SHA-256 digest")
    return Proposal(
        id=values["id"],
        finding_id=values["finding_id"],
        path=values["path"],
        original_sha256=values["original_sha256"],
        before=values["before"],
        after=values["after"],
        rationale=values["rationale"],
        estimated_tokens_saved=savings,
        risk=values["risk"],
    )


def parse_proposals(data: object) -> tuple[Proposal, ...]:
    """Parse a bounded JSON array of uniquely identified proposals."""
    if not isinstance(data, list) or len(data) > MAX_PROPOSALS:
        raise ValueError("Proposals must be a bounded JSON array")
    proposals = tuple(proposal_from_dict(item) for item in data)
    if len({proposal.id for proposal in proposals}) != len(proposals):
        raise ValueError("Duplicate proposal IDs")
    total = sum(len(p.before.encode()) + len(p.after.encode()) for p in proposals)
    if total > MAX_PROPOSAL_TEXT_BYTES:
        raise ValueError("Proposal text exceeds the total size limit")
    return proposals


def _reject_link(path: Path) -> os.stat_result:
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
        raise ValueError(f"Links and reparse points are not editable: {path}")
    return info


def _safe_root(root: Path) -> Path:
    absolute = root.absolute()
    try:
        for component in (*reversed(absolute.parents), absolute):
            _reject_link(component)
        if not absolute.is_dir():
            raise ValueError("Project root must be a directory")
        return absolute.resolve(strict=True)
    except OSError as exc:
        raise ValueError("Project root is unavailable") from exc


def _safe_target(root: Path, relative: str) -> Path:
    windows = PureWindowsPath(relative)
    if not relative or windows.drive or windows.root or "\\" in relative:
        raise ValueError("Proposal path must be a canonical relative POSIX path")
    components = relative.split("/")
    for component in components:
        if (
            component in {"", ".", ".."}
            or component.endswith((".", " "))
            or any(ord(char) < 32 or char in ':*?<>|"' for char in component)
            or component.split(".", 1)[0].upper() in _RESERVED
        ):
            raise ValueError("Unsafe or reserved proposal path component")
    if not is_instruction_path(Path(relative)):
        raise ValueError("Target is not a recognized instruction inventory file")
    target = root
    try:
        for component in components:
            target /= component
            info = _reject_link(target)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Target must be an ordinary file without hard links")
        if not target.resolve(strict=True).is_relative_to(root):
            raise ValueError("Target is outside the project root")
    except OSError as exc:
        raise ValueError("Proposal target is unavailable") from exc
    return target


def _read_utf8(path: Path) -> tuple[bytes, str]:
    try:
        with path.open("rb") as stream:
            raw = stream.read(MAX_FILE_BYTES + 1)
        if len(raw) > MAX_FILE_BYTES:
            raise ValueError("Instruction file exceeds the edit size limit")
        return raw, raw.decode("utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError("Instruction file must be readable UTF-8") from exc


def _deduplicate(text: str) -> str:
    # Abstain on markup that can change whether a paragraph is quoted or executable.
    if any(marker in text for marker in ("```", "~~~", "<", ">")):
        return text
    if re.search(r"(?m)^\s*:::", text) or "\ufeff" in text.removeprefix("\ufeff"):
        return text
    if re.search(r"\b(?:examples?|samples?|quotes?|quoted|demonstrations?)\b", text, re.IGNORECASE):
        return text
    if "\r" in text.replace("\r\n", "") or ("\r\n" in text and "\n" in text.replace("\r\n", "")):
        return text
    paragraphs = list(re.finditer(r"[^\r\n].*?(?=(?:\r?\n[ \t]*\r?\n)|\Z)", text, re.DOTALL))
    removals: list[tuple[int, int]] = []
    previous: re.Match[str] | None = None
    for paragraph in paragraphs:
        content = paragraph.group().removesuffix("\r\n").removesuffix("\n")
        visible = content.removeprefix("\ufeff")
        lines = visible.splitlines()
        plain = (
            len(visible) >= 40
            and _IMPERATIVE.match(visible) is not None
            and not any(
                char in "\"'`"
                or unicodedata.category(char) in {"Pi", "Pf"}
                or char in "‚„〝〞〟「」『』"
                for char in visible
            )
            and all(line and not line[0].isspace() and line[0].isalnum() for line in lines)
        )
        if plain and previous is not None:
            previous_content = previous.group().removesuffix("\r\n").removesuffix("\n")
            if visible == previous_content.removeprefix("\ufeff") and not (
                text[previous.end() : paragraph.start()].strip()
            ):
                removals.append(
                    (
                        previous.start() + len(previous_content),
                        paragraph.start() + len(content),
                    )
                )
        previous = paragraph if plain else None
    for start, end in reversed(removals):
        text = text[:start] + text[end:]
    return text


def _canonical(relative: str, raw: bytes, text: str, finding_id: str) -> Proposal | None:
    after = _deduplicate(text)
    if after == text:
        return None
    original_hash = hashlib.sha256(raw).hexdigest()
    identity = json.dumps(
        [relative, original_hash, after], ensure_ascii=True, separators=(",", ":")
    ).encode()
    return Proposal(
        id="p-" + hashlib.sha256(identity).hexdigest(),
        finding_id=finding_id,
        path=relative,
        original_sha256=original_hash,
        before=text,
        after=after,
        rationale=_RATIONALE,
        estimated_tokens_saved=max(0, count_text(text) - count_text(after)),
        risk="low",
    )


def propose(root: Path, capture: Capture, findings: tuple[Finding, ...]) -> tuple[Proposal, ...]:
    """Recommend only eligible current instruction files in an inventory capture."""
    if capture.level != "inventory":
        return ()
    safe_root = _safe_root(root)
    available = {path.as_posix() for path in instruction_paths(safe_root)}
    proposals: list[Proposal] = []
    seen: set[str] = set()
    for segment in capture.segments:
        if (
            segment.kind not in {"instruction", "skill"}
            or segment.source in seen
            or segment.source not in available
        ):
            continue
        seen.add(segment.source)
        relevant = next(
            (
                finding
                for finding in findings
                if finding.analyzer == "duplicate"
                and any(e.source == segment.source for e in finding.evidence)
            ),
            None,
        )
        if relevant is None:
            continue
        try:
            target = _safe_target(safe_root, segment.source)
            raw, text = _read_utf8(target)
        except ValueError:
            continue
        # The capture can nominate a candidate; only current recognized files authorize edits.
        if segment.text.removeprefix("\ufeff").replace("\r\n", "\n") != (
            text.removeprefix("\ufeff").replace("\r\n", "\n")
        ):
            continue
        proposal = _canonical(segment.source, raw, text, relevant.id)
        if proposal is not None:
            proposals.append(proposal)
    return tuple(sorted(proposals, key=lambda proposal: proposal.path))


@dataclass(frozen=True)
class _Prepared:
    path: Path
    raw: bytes
    replacement: Path
    backup: Path
    mode: int


def _temporary(target: Path, raw: bytes, mode: int, suffix: str) -> Path:
    descriptor, name = tempfile.mkstemp(
        prefix=f".{target.name}.context-xray-", suffix=suffix, dir=target.parent
    )
    path = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(mode)
        return path
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def apply_selected(
    root: Path, proposals: tuple[Proposal, ...], selected_ids: tuple[str, ...]
) -> tuple[str, ...]:
    """Regenerate selected edits, preflight all, then apply with original backups.

    Callers importing a workbook selection must also validate its report digest.
    No report-supplied replacement is trusted as an allowed transformation.
    """
    if not isinstance(proposals, tuple) or not all(isinstance(p, Proposal) for p in proposals):
        raise ValueError("Proposals must be a tuple of validated Proposal records")
    validated = parse_proposals([asdict(proposal) for proposal in proposals])
    if not isinstance(selected_ids, tuple) or not all(isinstance(i, str) for i in selected_ids):
        raise ValueError("Selections must be a tuple of proposal IDs")
    if len(set(selected_ids)) != len(selected_ids):
        raise ValueError("Duplicate selected proposal IDs")
    known = {proposal.id: proposal for proposal in validated}
    if any(identifier not in known for identifier in selected_ids):
        raise ValueError("Unknown selected proposal ID")
    if not selected_ids:
        return ()
    safe_root = _safe_root(root)
    available = {path.as_posix() for path in instruction_paths(safe_root)}
    selected = [known[identifier] for identifier in selected_ids]
    if len({p.path.casefold() for p in selected}) != len(selected):
        raise ValueError("Conflicting edits to the same file")
    preflight: list[tuple[Path, bytes, Proposal, int]] = []
    for proposal in selected:
        target = _safe_target(safe_root, proposal.path)
        if proposal.path not in available:
            raise ValueError("Target is not in the current bounded instruction inventory")
        raw, text = _read_utf8(target)
        if hashlib.sha256(raw).hexdigest() != proposal.original_sha256:
            raise ValueError("Stale instruction file; capture and review it again")
        if _canonical(proposal.path, raw, text, proposal.finding_id) != proposal:
            raise ValueError("Proposal differs from the allowed current transformation")
        mode = stat.S_IMODE(target.stat().st_mode)
        if not mode & stat.S_IWUSR:
            raise ValueError("Read-only instruction files require manual editing")
        preflight.append((target, raw, proposal, mode))
    prepared: list[_Prepared] = []
    committed: list[_Prepared] = []
    try:
        for target, raw, proposal, mode in preflight:
            backup = _temporary(target, raw, mode, ".bak")
            try:
                replacement = _temporary(target, proposal.after.encode("utf-8"), mode, ".tmp")
            except OSError:
                backup.unlink(missing_ok=True)
                raise
            prepared.append(_Prepared(target, raw, replacement, backup, mode))
        # Repeat checks immediately before committing; this is not a compare-and-swap.
        for item, proposal in zip(prepared, selected, strict=True):
            _safe_target(safe_root, proposal.path)
            if _read_utf8(item.path)[0] != item.raw:
                raise ValueError("Instruction file changed while preparing edits")
        for item in prepared:
            os.replace(item.replacement, item.path)
            committed.append(item)
    except ValueError:
        for item in prepared:
            item.backup.unlink(missing_ok=True)
        raise
    except OSError as exc:
        failed_rollbacks: list[str] = []
        for item in reversed(committed):
            rollback: Path | None = None
            try:
                rollback = _temporary(item.path, item.raw, item.mode, ".rollback")
                os.replace(rollback, item.path)
            except OSError:
                failed_rollbacks.append(str(item.path))
            finally:
                if rollback is not None:
                    rollback.unlink(missing_ok=True)
        backups = ", ".join(str(item.backup) for item in prepared)
        detail = f"Rollback incomplete for: {failed_rollbacks}. " if failed_rollbacks else ""
        raise OSError(f"Apply failed. {detail}Original backups: {backups}") from exc
    finally:
        for item in prepared:
            item.replacement.unlink(missing_ok=True)
    return tuple(proposal.path for proposal in selected)
