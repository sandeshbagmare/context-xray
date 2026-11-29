"""Immutable shared records with validation at construction boundaries.

Evidence lines are one-based and inclusive within the cited segment text. Request
sources are JSON pointers, never assertions about an original instruction file.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

AnalyzerName = Literal[
    "duplicate", "contradiction", "stale-reference", "oversized-output", "routing", "prompt-quality"
]
Confidence = Literal["low", "medium", "high"]
Severity = Literal["info", "low", "medium", "high", "critical"]
SegmentKind = Literal[
    "system",
    "developer",
    "user",
    "assistant",
    "tool-output",
    "tool-schema",
    "instruction",
    "skill",
    "metadata",
    "opaque",
]
CaptureLevel = Literal["inventory", "client-request", "partial-trace"]

ANALYZERS: tuple[str, ...] = (
    "duplicate",
    "contradiction",
    "stale-reference",
    "oversized-output",
    "routing",
    "prompt-quality",
)
OBSERVATION_METHODS: tuple[str, ...] = (
    "unknown", "candidate-instruction-inventory", "supplied-request-import",
    "supplied-capture-import",
)


def _string(value: object, name: str, *, empty: bool = False) -> None:
    if not isinstance(value, str) or (not empty and not value.strip()):
        raise ValueError(f"{name} must be {'a' if empty else 'a nonempty'} string")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{name} must contain valid Unicode") from error


def _integer(value: object, name: str, minimum: int = 0) -> None:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _strings(value: object, name: str) -> None:
    if not isinstance(value, tuple):
        raise ValueError(f"{name} must be a tuple of strings")  # noqa: TRY004 - record validation
    for item in value:
        _string(item, name)


@dataclass(frozen=True)
class Segment:
    id: str
    kind: str
    text: str
    source: str
    start_line: int = 1

    def __post_init__(self) -> None:
        for name in ("id", "kind", "source"):
            _string(getattr(self, name), name)
        if self.kind not in (
            "system",
            "developer",
            "user",
            "assistant",
            "tool-output",
            "tool-schema",
            "instruction",
            "skill",
            "metadata",
            "opaque",
        ):
            raise ValueError("unknown segment kind")
        _string(self.text, "text", empty=True)
        _integer(self.start_line, "start_line", 1)


@dataclass(frozen=True)
class Capture:
    environment: str
    level: str
    segments: tuple[Segment, ...]
    limitations: tuple[str, ...]
    schema_version: int = 1
    captured_at: str = ""
    environment_version: str = "unknown"
    request_id: str = "unknown"
    payload_complete: bool = False
    effective_context_complete: bool = False
    parser_version: str = "1"
    observation_method: str = "unknown"

    def __post_init__(self) -> None:
        for name in (
            "environment", "level", "environment_version", "request_id", "parser_version",
            "observation_method",
        ):
            _string(getattr(self, name), name)
        _string(self.captured_at, "captured_at", empty=True)
        if self.captured_at:
            try:
                timestamp = datetime.fromisoformat(self.captured_at)
            except ValueError as error:
                raise ValueError("captured_at must be an ISO8601 timestamp") from error
            offset = timestamp.utcoffset()
            if timestamp.tzinfo is None or offset is None or offset.total_seconds() != 0:
                raise ValueError("captured_at must use UTC")
        if self.level not in ("inventory", "client-request", "partial-trace"):
            raise ValueError("unknown capture level")
        if self.observation_method not in OBSERVATION_METHODS:
            raise ValueError("unknown capture observation method")
        if (
            self.observation_method == "candidate-instruction-inventory" and self.level != "inventory"
            or self.observation_method == "supplied-request-import" and self.level != "client-request"
        ):
            raise ValueError("capture observation method is incompatible with level")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("unsupported capture schema_version")
        if not isinstance(self.segments, tuple) or any(
            not isinstance(s, Segment) for s in self.segments
        ):
            raise ValueError("segments must be a tuple of Segment records")
        if len({s.id for s in self.segments}) != len(self.segments):
            raise ValueError("duplicate segment IDs")
        _strings(self.limitations, "limitations")
        if (
            type(self.payload_complete) is not bool
            or type(self.effective_context_complete) is not bool
        ):
            raise ValueError("completeness flags must be booleans")
        if self.level != "client-request" and self.payload_complete:
            raise ValueError("inventory/partial traces cannot establish complete client payloads")
        if self.effective_context_complete:
            raise ValueError(
                "schema v1 cannot establish provider-final effective context completeness"
            )


@dataclass(frozen=True)
class Evidence:
    source: str
    start_line: int
    end_line: int
    text: str

    def __post_init__(self) -> None:
        _string(self.source, "source")
        _string(self.text, "text", empty=True)
        _integer(self.start_line, "start_line", 1)
        _integer(self.end_line, "end_line", self.start_line)


@dataclass(frozen=True)
class Finding:
    id: str
    analyzer: str
    severity: str
    confidence: str
    method: str
    message: str
    evidence: tuple[Evidence, ...]
    sources: tuple[str, ...]
    experimental: bool = True

    def __post_init__(self) -> None:
        for name in ("id", "method", "message"):
            _string(getattr(self, name), name)
        if self.analyzer not in ANALYZERS:
            raise ValueError("unknown analyzer")
        if self.severity not in ("info", "low", "medium", "high", "critical"):
            raise ValueError("unknown severity")
        if self.confidence not in ("low", "medium", "high"):
            raise ValueError("unknown confidence")
        if not isinstance(self.evidence, tuple) or any(
            not isinstance(e, Evidence) for e in self.evidence
        ):
            raise ValueError("evidence must be a tuple of Evidence records")
        _strings(self.sources, "sources")
        if type(self.experimental) is not bool:
            raise ValueError("experimental must be boolean")


@dataclass(frozen=True)
class Proposal:
    id: str
    finding_id: str
    path: str
    original_sha256: str
    before: str
    after: str
    rationale: str
    estimated_tokens_saved: int
    risk: str

    def __post_init__(self) -> None:
        for name in ("id", "finding_id", "path", "rationale", "risk"):
            _string(getattr(self, name), name)
        for name in ("before", "after"):
            _string(getattr(self, name), name, empty=True)
        if (
            not isinstance(self.original_sha256, str)
            or len(self.original_sha256) != 64
            or any(char not in "0123456789abcdef" for char in self.original_sha256)
        ):
            raise ValueError("original_sha256 must be a lowercase SHA-256 digest")
        _integer(self.estimated_tokens_saved, "estimated_tokens_saved")


@dataclass(frozen=True)
class AnalysisConfig:
    tool_output_limit: int = 4000
    min_duplicate_chars: int = 40

    def __post_init__(self) -> None:
        _integer(self.tool_output_limit, "tool_output_limit", 1)
        _integer(self.min_duplicate_chars, "min_duplicate_chars", 1)
