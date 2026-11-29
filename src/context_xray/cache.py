"""Local, content-sensitive findings cache; never a source of edit authority.

Evidence passages are stored in plain text. Hashing the cache key does not
anonymize those passages. Full captures and unrelated source text are not stored.
Malformed, obsolete or unavailable cache entries are recomputed offline.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import cast

from . import analyzers, tokens
from .models import AnalysisConfig, Capture, Evidence, Finding

CACHE_VERSION = 1
_MAX_CACHE_BYTES = 16 * 1024 * 1024
_FINDING_FIELDS = {
    "id",
    "analyzer",
    "severity",
    "confidence",
    "method",
    "message",
    "evidence",
    "sources",
    "experimental",
}
_EVIDENCE_FIELDS = {"source", "start_line", "end_line", "text"}


def cache_key(
    capture: Capture,
    root: Path | None = None,
    config: AnalysisConfig | None = None,
) -> str:
    """Fingerprint complete ordered capture, policies, versions and references."""
    document = {
        "cache_version": CACHE_VERSION,
        "analyzer_version": analyzers.ANALYZER_VERSION,
        "analyzers": analyzers.ANALYZERS,
        "count_method": tokens.COUNT_METHOD,
        "capture": asdict(capture),
        "config": asdict(config or AnalysisConfig()),
        "root": str(root.resolve()) if root is not None else None,
        "dependencies": analyzers.reference_dependencies(capture, root),
    }
    return hashlib.sha256(_canonical_json(document).encode("utf-8")).hexdigest()


def analyze_cached(
    capture: Capture,
    cache_dir: Path,
    root: Path | None = None,
    config: AnalysisConfig | None = None,
) -> tuple[Finding, ...]:
    """Reuse validated local findings; cache I/O failures do not block analysis."""
    key = cache_key(capture, root, config)
    path = cache_dir / (key + ".json")
    cached = _load(path, key, capture)
    if cached is not None:
        return cached
    findings = analyzers.analyze(capture, root, config)
    # A changing filesystem must not associate a result with obsolete dependencies.
    if key == cache_key(capture, root, config):
        _store(path, key, findings)
    return findings


def _canonical_json(value: object) -> str:
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def _object_without_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate cache object key")
        result[key] = value
    return result


def _reject_constant(value: str) -> object:
    raise ValueError(f"Nonfinite cache number: {value}")


def _load(path: Path, key: str, capture: Capture) -> tuple[Finding, ...] | None:
    try:
        with path.open("rb") as stream:
            contents = stream.read(_MAX_CACHE_BYTES + 1)
        if len(contents) > _MAX_CACHE_BYTES:
            return None
        value: object = json.loads(
            contents.decode("utf-8"),
            object_pairs_hook=_object_without_duplicates,
            parse_constant=_reject_constant,
        )
        document = _record(value, {"schema_version", "key", "findings"})
        if (
            type(document["schema_version"]) is not int
            or document["schema_version"] != CACHE_VERSION
        ):
            return None
        if document["key"] != key:
            return None
        raw_findings = _array(document["findings"])
        findings = tuple(_finding(item, capture) for item in raw_findings)
        if len({finding.id for finding in findings}) != len(findings):
            return None
        return findings
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError):
        return None


def _record(value: object, fields: set[str]) -> dict[str, object]:
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError("Unexpected cache object schema")
    return cast(dict[str, object], value)


def _array(value: object) -> list[object]:
    if not isinstance(value, list):
        raise TypeError("Expected cache array")
    return value


def _string(value: object, *, empty: bool = False) -> str:
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise ValueError("Expected nonempty cache string")
    return value


def _finding(value: object, capture: Capture) -> Finding:
    record = _record(value, _FINDING_FIELDS)
    analyzer = _string(record["analyzer"])
    severity = _string(record["severity"])
    confidence = _string(record["confidence"])
    if analyzer not in analyzers.ANALYZERS:
        raise ValueError("Unknown cached analyzer")
    if severity not in {"info", "low", "medium", "high", "critical"}:
        raise ValueError("Unknown cached severity")
    if confidence not in {"low", "medium", "high"}:
        raise ValueError("Unknown cached confidence")
    experimental = record["experimental"]
    if type(experimental) is not bool:
        raise ValueError("Expected cached experimental boolean")
    evidence = tuple(_evidence(item, capture) for item in _array(record["evidence"]))
    sources = tuple(_string(item) for item in _array(record["sources"]))
    if not evidence or not sources:
        raise ValueError("Cached findings require evidence and provenance")
    return Finding(
        id=_string(record["id"]),
        analyzer=analyzer,
        severity=severity,
        confidence=confidence,
        method=_string(record["method"]),
        message=_string(record["message"]),
        evidence=evidence,
        sources=sources,
        experimental=experimental,
    )


def _evidence(value: object, capture: Capture) -> Evidence:
    record = _record(value, _EVIDENCE_FIELDS)
    source = _string(record["source"])
    text = _string(record["text"], empty=True)
    start, end = record["start_line"], record["end_line"]
    if type(start) is not int or type(end) is not int or start < 1 or end < start:
        raise ValueError("Invalid cached evidence span")
    for segment in capture.segments:
        if source != segment.source:
            continue
        lines = segment.text.splitlines(keepends=True) or [""]
        left = start - segment.start_line
        right = end - segment.start_line + 1
        if left < 0 or right > len(lines):
            continue
        passage = "".join(lines[left:right])
        without_final_newline = passage.removesuffix("\r\n").removesuffix("\n").removesuffix("\r")
        if text in (passage, without_final_newline):
            return Evidence(source, start, end, text)
    raise ValueError("Cached evidence does not match capture")


def _store(path: Path, key: str, findings: tuple[Finding, ...]) -> None:
    temporary: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        contents = _canonical_json(
            {
                "schema_version": CACHE_VERSION,
                "key": key,
                "findings": [asdict(finding) for finding in findings],
            }
        )
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=".context-xray-",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(contents)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    except OSError:
        pass
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
