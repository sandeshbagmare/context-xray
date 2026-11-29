"""Bounded offline request import and candidate instruction inventory.

Unknown request fields are retained as opaque JSON segments. Their token counts
describe serialized available text, not provider-final prompt arrangement.
"""

import hashlib
import json
import math
import os
import stat
from datetime import UTC, datetime
from pathlib import Path

from .models import OBSERVATION_METHODS, Capture, Segment

MAX_JSON_BYTES = 8_000_000
MAX_DEPTH = 40
MAX_NODES = 100_000
MAX_SEGMENTS = 10_000
MAX_INVENTORY_ENTRIES = 20_000
MAX_INVENTORY_FILE_BYTES = 1_000_000
MAX_INVENTORY_DEPTH = 20
_EXCLUDED = frozenset(
    name.casefold()
    for name in (
        {
            ".git",
            ".hg",
            ".svn",
            "node_modules",
            ".venv",
            "venv",
            "env",
            "__pycache__",
            ".mypy_cache",
            ".ruff_cache",
            ".pytest_cache",
            "build",
            "dist",
            "site-packages",
            ".cache",
            ".aws",
            ".ssh",
            ".gnupg",
            "AppData",
            "sessions",
            "history",
        }
    )
)
_SKILL_HOSTS = frozenset({".agents", ".claude", ".codex", ".cursor", ".opencode", ".github"})


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _pointer(parent: str, key: str | int) -> str:
    return parent + "/" + str(key).replace("~", "~0").replace("/", "~1")


def _json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _validate_json(data: object) -> None:
    """Bound the object before recursive parsing/serialization, including cycles."""
    stack: list[tuple[object, int]] = [(data, 0)]
    nodes = 0
    text_bytes = 0
    while stack:
        value, depth = stack.pop()
        nodes += 1
        if depth > MAX_DEPTH or nodes > MAX_NODES:
            raise ValueError("JSON input exceeds depth/node limit or contains a cycle")
        if isinstance(value, str):
            try:
                text_bytes += len(value.encode("utf-8"))
            except UnicodeEncodeError as error:
                raise ValueError("invalid Unicode in JSON") from error
        elif isinstance(value, dict):
            for key, item in value.items():
                if not isinstance(key, str):
                    raise ValueError("JSON object keys must be strings")  # noqa: TRY004 - import validation
                stack.append((key, depth + 1))
                stack.append((item, depth + 1))
        elif isinstance(value, list):
            stack.extend((item, depth + 1) for item in value)
        elif (
            value is None
            or type(value) in (bool, int)
            or type(value) is float
            and math.isfinite(value)
        ):
            pass
        else:
            raise ValueError("input must contain finite JSON values only")
        if text_bytes > MAX_JSON_BYTES:
            raise ValueError("JSON input exceeds byte limit")
    if len(_json_text(data).encode("utf-8")) > MAX_JSON_BYTES:
        raise ValueError("JSON input exceeds byte limit")


def _object(value: object, name: str) -> dict[str, object]:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise ValueError(f"{name} must be an object")
    return dict(value)


def _list(value: object, name: str) -> list[object]:
    if not isinstance(value, list):
        raise ValueError(f"{name} must be an array")  # noqa: TRY004 - import validation
    return list(value)


def _string(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")  # noqa: TRY004 - import validation
    return value


def _integer(value: object, name: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{name} must be an integer")
    return value


def _boolean(value: object, name: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{name} must be boolean")
    return value


def _serialized_capture(data: dict[str, object]) -> Capture:
    allowed = {
        "environment",
        "level",
        "segments",
        "limitations",
        "schema_version",
        "captured_at",
        "environment_version",
        "request_id",
        "payload_complete",
        "effective_context_complete",
        "parser_version",
        "observation_method",
    }
    if set(data) - allowed:
        raise ValueError("unknown serialized capture fields")
    if _string(data.get("observation_method", "unknown"), "observation_method") not in OBSERVATION_METHODS:
        raise ValueError("unknown capture observation method")
    if data.get("effective_context_complete", False) is not False:
        raise ValueError(
            "imported capture cannot establish provider-final effective context completeness"
        )
    if data.get("payload_complete", False) is not False:
        raise ValueError("imported capture completeness cannot be verified")
    segments: list[Segment] = []
    for value in _list(data.get("segments"), "segments"):
        segment = _object(value, "segment")
        if set(segment) - {"id", "kind", "text", "source", "start_line"}:
            raise ValueError("unknown segment fields")
        segments.append(
            Segment(
                _string(segment.get("id"), "segment.id"),
                _string(segment.get("kind"), "segment.kind"),
                _string(segment.get("text"), "segment.text"),
                _string(segment.get("source"), "segment.source"),
                _integer(segment.get("start_line", 1), "segment.start_line"),
            )
        )
    if len(segments) > MAX_SEGMENTS:
        raise ValueError("capture exceeds segment limit")
    return Capture(
        _string(data.get("environment"), "environment"),
        _string(data.get("level"), "level"),
        tuple(segments),
        tuple(
            dict.fromkeys(
                [
                    *(
                        _string(value, "limitation")
                        for value in _list(data.get("limitations"), "limitations")
                    ),
                    "Imported serialized capture metadata, completeness, and source paths are unverified declarations; no original files were read.",
                    "Available text estimates cannot establish unavailable media cost or provider-final context.",
                ]
            )
        ),
        _integer(data.get("schema_version", 1), "schema_version"),
        _string(data.get("captured_at", ""), "captured_at"),
        _string(data.get("environment_version", "unknown"), "environment_version"),
        _string(data.get("request_id", "unknown"), "request_id"),
        _boolean(data.get("payload_complete", False), "payload_complete"),
        _boolean(data.get("effective_context_complete", False), "effective_context_complete"),
        _string(data.get("parser_version", "1"), "parser_version"),
        observation_method="supplied-capture-import",
    )


class _RequestParser:
    def __init__(self) -> None:
        self.segments: list[Segment] = []
        self.ids: set[str] = set()
        self.limitations = [
            "Imported client payload only; provider transformations and effective context remain unknown.",
            "All supplied fields are preserved; authenticity and completeness of the original client payload are unverified.",
            "JSON pointers identify request fields, not original instruction files; line spans refer to segment text.",
            "Opaque fields retain serialized values; text estimates do not reproduce provider tokenization or billing.",
            "Redactions or transformations performed before import cannot be detected or recovered.",
        ]

    def add(self, kind: str, text: str, source: str) -> None:
        if len(self.segments) >= MAX_SEGMENTS:
            raise ValueError("request exceeds segment limit")
        digest = hashlib.sha256((source + "\0" + kind + "\0" + text).encode("utf-8")).hexdigest()[
            :24
        ]
        self.segments.append(Segment(digest, kind, text, source))

    def identifier(self, data: dict[str, object]) -> None:
        if "id" in data:
            identifier = _string(data["id"], "id")
            if not identifier.strip() or identifier in self.ids:
                raise ValueError("empty or duplicate record ID")
            self.ids.add(identifier)

    def extras(self, data: dict[str, object], used: set[str], source: str) -> None:
        for key, value in data.items():
            if key not in used:
                self.add("opaque", _json_text(value), _pointer(source, key))

    def content(self, value: object, kind: str, source: str, *, allow_null: bool = False) -> None:
        if isinstance(value, str):
            self.add(kind, value, source)
            return
        if value is None and allow_null:
            self.add("opaque", "null", source)
            return
        for index, item in enumerate(_list(value, source)):
            block = _object(item, "content block")
            block_source = _pointer(source, index)
            block_type = _string(block.get("type"), "content block type")
            self.identifier(block)
            if block_type in ("text", "input_text", "output_text"):
                self.add(
                    kind, _string(block.get("text"), "content text"), _pointer(block_source, "text")
                )
                self.extras(block, {"text"}, block_source)
            elif block_type == "tool_result":
                _string(block.get("tool_use_id"), "tool_use_id")
                if "content" in block:
                    self.content(block["content"], "tool-output", _pointer(block_source, "content"))
                self.extras(block, {"content"}, block_source)
            else:
                if block_type == "tool_use":
                    _string(block.get("id"), "tool_use.id")
                    _string(block.get("name"), "tool_use.name")
                    _object(block.get("input"), "tool_use.input")
                self.add("opaque", _json_text(block), block_source)
                if block_type != "tool_use":
                    self.limitations.append(
                        "Unsupported or media content is retained opaquely; media token cost is unknown."
                    )

    def messages(self, value: object, source: str, *, responses: bool = False) -> None:
        for index, item in enumerate(_list(value, source)):
            message = _object(item, "message/input item")
            message_source = _pointer(source, index)
            self.identifier(message)
            item_type = _string(message.get("type", "message"), "input item type")
            if responses and item_type == "function_call_output":
                _string(message.get("call_id"), "call_id")
                self.content(
                    message.get("output"), "tool-output", _pointer(message_source, "output")
                )
                self.extras(message, {"output"}, message_source)
                continue
            if responses and item_type != "message":
                if item_type == "function_call":
                    _string(message.get("call_id"), "function_call.call_id")
                    _string(message.get("name"), "function_call.name")
                    _string(message.get("arguments"), "function_call.arguments")
                self.add("opaque", _json_text(message), message_source)
                if item_type == "item_reference":
                    _string(message.get("id"), "item_reference.id")
                    self.limitations.append("Referenced items leave effective history unresolved.")
                continue
            role = _string(message.get("role"), "message.role")
            if role not in ("system", "developer", "user", "assistant", "tool", "function"):
                raise ValueError("unsupported message role")
            kind = "tool-output" if role in ("tool", "function") else role
            if "content" not in message and not (
                role == "assistant"
                and ("tool_calls" in message or message.get("function_call") is not None)
            ):
                raise ValueError("message requires content")
            if "content" in message:
                self.content(
                    message["content"],
                    kind,
                    _pointer(message_source, "content"),
                    allow_null=role == "assistant",
                )
            if "tool_calls" in message:
                for call in _list(message["tool_calls"], "tool_calls"):
                    tool_call = _object(call, "tool call")
                    self.identifier(tool_call)
                    _string(tool_call.get("id"), "tool_call.id")
                    call_type = _string(tool_call.get("type"), "tool_call.type")
                    if call_type == "function":
                        function = _object(tool_call.get("function"), "tool_call.function")
                        _string(function.get("name"), "function.name")
                        _string(function.get("arguments"), "function.arguments")
            if message.get("function_call") is not None:
                function = _object(message["function_call"], "function_call")
                _string(function.get("name"), "function_call.name")
                _string(function.get("arguments"), "function_call.arguments")
            self.extras(
                message, {"content", "role"} if role != "function" else {"content"}, message_source
            )


def parse_request(data: object, environment: str = "generic") -> Capture:
    """Import one raw supported request or serialized capture, without model calls.

    Supported raw shapes are OpenAI Chat/Responses and Anthropic Messages. Trace
    exports must first be explicitly split and normalized as partial captures.
    """
    _validate_json(data)
    request = _object(data, "request")
    if any(key in request for key in ("requests", "prompts", "calls", "events")):
        raise ValueError("multi-call/trace exports require explicit single-request extraction")
    if "segments" in request:
        return _serialized_capture(request)
    if ("messages" in request) == ("input" in request):
        raise ValueError("exactly one messages or input field is required")
    parser = _RequestParser()
    used: set[str] = set()
    for key in ("system", "instructions"):
        if key in request:
            parser.content(request[key], "system", _pointer("#", key))
            used.add(key)
    if "messages" in request:
        parser.messages(request["messages"], "#/messages")
        used.add("messages")
    else:
        if isinstance(request["input"], str):
            parser.content(request["input"], "user", "#/input")
        else:
            parser.messages(request["input"], "#/input", responses=True)
        used.add("input")
    if "tools" in request:
        for index, value in enumerate(_list(request["tools"], "tools")):
            tool = _object(value, "tool schema")
            if not tool:
                raise ValueError("tool schema cannot be empty")
            if "type" in tool:
                _string(tool["type"], "tool.type")
            if tool.get("type") == "function":
                function = (
                    _object(tool["function"], "tool.function") if "function" in tool else tool
                )
                _string(function.get("name"), "function.name")
                if "parameters" in function:
                    _object(function["parameters"], "function.parameters")
            elif "input_schema" in tool:
                _string(tool.get("name"), "tool.name")
                _object(tool["input_schema"], "tool.input_schema")
            elif "type" not in tool:
                raise ValueError("tool requires function type or Anthropic input_schema")
            parser.add("tool-schema", _json_text(tool), _pointer("#/tools", index))
        used.add("tools")
    if "functions" in request:
        for index, value in enumerate(_list(request["functions"], "functions")):
            function = _object(value, "function schema")
            _string(function.get("name"), "function.name")
            if "parameters" in function:
                _object(function["parameters"], "function.parameters")
            parser.add(
                "tool-schema",
                _json_text(function),
                _pointer("#/functions", index),
            )
        used.add("functions")
    if request.get("previous_response_id") is not None or request.get("conversation") is not None:
        if request.get("previous_response_id") is not None:
            _string(request["previous_response_id"], "previous_response_id")
        if request.get("conversation") is not None:
            conversation = request["conversation"]
            if not isinstance(conversation, str):
                _string(_object(conversation, "conversation").get("id"), "conversation.id")
        parser.limitations.append(
            "Server-side conversation/history references are unresolved by this payload."
        )
    parser.extras(request, used, "#")
    request_id = request.get("request_id", "unknown")
    return Capture(
        environment,
        "client-request",
        tuple(parser.segments),
        tuple(dict.fromkeys(parser.limitations)),
        captured_at=_now(),
        request_id=_string(request_id, "request_id"),
        payload_complete=False,
        observation_method="supplied-request-import",
    )


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object keys are not accepted")
        result[key] = value
    return result


def _nonfinite(value: str) -> object:
    raise ValueError(f"nonfinite JSON number: {value}")


def _is_link(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def _has_link_component(path: Path) -> bool:
    return any(_is_link(component) for component in (path.absolute(), *path.absolute().parents))


def load_capture(path: Path, environment: str = "generic") -> Capture:
    """Load a bounded UTF-8 JSON file; reject ambiguous and nonfinite JSON."""
    if _has_link_component(path) or not path.is_file():
        raise ValueError("capture must be a regular non-link file")
    if path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError("capture file exceeds byte limit")
    with path.open("rb") as stream:
        raw = stream.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError("capture file exceeds byte limit")
    try:
        data: object = json.loads(
            raw.decode("utf-8-sig"), object_pairs_hook=_unique_object, parse_constant=_nonfinite
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
        raise ValueError("invalid or excessively nested UTF-8 JSON capture") from error
    return parse_request(data, environment)


def is_instruction_path(relative: Path) -> bool:
    """Recognize project inventory candidates; presence never proves loading."""
    parts = relative.parts
    if (
        not parts
        or relative.is_absolute()
        or relative.drive
        or relative.anchor
        or any(part in (".", "..") for part in parts)
    ):
        return False
    if any(part.casefold() in _EXCLUDED for part in parts):
        return False
    parts = tuple(part.casefold() for part in parts) if os.name == "nt" else parts
    name = parts[-1]
    if name in (
        ("agents.md", "agents.override.md", "claude.md")
        if os.name == "nt"
        else ("AGENTS.md", "AGENTS.override.md", "CLAUDE.md")
    ):
        return True
    if len(parts) >= 3 and name == ("skill.md" if os.name == "nt" else "SKILL.md"):
        return any(
            parts[i] in _SKILL_HOSTS and parts[i + 1] == "skills" for i in range(len(parts) - 2)
        )
    if len(parts) >= 2 and parts[-2:] == (".github", "copilot-instructions.md"):
        return True
    for index in range(len(parts) - 2):
        pair = parts[index : index + 2]
        if pair == (".github", "instructions") and name.endswith(".instructions.md"):
            return True
        if pair == (".claude", "rules") and name.endswith(".md"):
            return True
        if pair == (".cursor", "rules") and name.endswith(".mdc"):
            return True
    return False


def instruction_paths(root: Path) -> tuple[Path, ...]:
    """Return safe, relative candidate paths in a bounded project traversal."""
    resolved = root.resolve()
    global_root = Path.home().resolve()
    if (
        _has_link_component(root)
        or not root.is_dir()
        or resolved == global_root
        or resolved == Path(root.anchor)
        or root.name.casefold() in _EXCLUDED
        or resolved == global_root / "AppData"
        or any(
            (global_root / name) == resolved or (global_root / name) in resolved.parents
            for name in (".aws", ".ssh", ".gnupg", ".codex", ".claude", ".agents", ".config")
        )
    ):
        raise ValueError("inventory root must be an explicit non-link project directory")
    pending = [(root, 0)]
    paths: list[Path] = []
    scanned = 0
    while pending:
        directory, depth = pending.pop()
        if _is_link(directory):
            continue
        with os.scandir(directory) as entries:
            for entry in entries:
                scanned += 1
                if scanned > MAX_INVENTORY_ENTRIES:
                    raise ValueError("inventory exceeds entry limit; select a smaller project root")
                path = Path(entry.path)
                if _is_link(path):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if entry.name.casefold() not in _EXCLUDED and depth < MAX_INVENTORY_DEPTH:
                        pending.append((path, depth + 1))
                elif entry.is_file(follow_symlinks=False):
                    relative = path.relative_to(root)
                    if is_instruction_path(relative):
                        paths.append(relative)
    return tuple(sorted(paths, key=lambda path: path.as_posix()))


def inventory(root: Path) -> Capture:
    """Read known instruction/skill candidates under the explicit project root."""
    segments: list[Segment] = []
    limitations = [
        "Candidate file inventory only; file presence does not establish request inclusion or loading.",
        "No global home, secrets, history, provider state, dynamic expansion, or installed host version was read.",
        "Traversal is bounded to known paths and depth; links/junctions and excluded directories are skipped.",
        "Inventory is a local snapshot; concurrent filesystem changes cannot be excluded across all platforms.",
    ]
    total = 0
    for relative in instruction_paths(root):
        path = root / relative
        if _is_link(path) or any(
            _is_link(parent) for parent in path.parents if parent != root and root in parent.parents
        ):
            continue
        with path.open("rb") as stream:
            raw = stream.read(MAX_INVENTORY_FILE_BYTES + 1)
        total += len(raw)
        if len(raw) > MAX_INVENTORY_FILE_BYTES or total > MAX_JSON_BYTES:
            raise ValueError("inventory exceeds text byte limit; select a smaller project root")
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            limitations.append(f"Skipped non-UTF-8 candidate: {relative.as_posix()}")
            continue
        source = relative.as_posix()
        identifier = hashlib.sha256((source + "\0" + text).encode("utf-8")).hexdigest()[:24]
        segments.append(
            Segment(
                identifier,
                "skill" if relative.name.casefold() == "skill.md" else "instruction",
                text,
                source,
            )
        )
    return Capture(
        "generic", "inventory", tuple(segments), tuple(limitations), captured_at=_now(),
        observation_method="candidate-instruction-inventory",
    )
