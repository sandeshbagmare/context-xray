"""Opt-in local Codex transport experiment; no real model or billing measurement.

Sources retrieved 2026-11-29: research/findings/R01.md. Custom providers and
no-auth configuration: https://learn.chatgpt.com/docs/auth#alternative-model-providers
The subprocess receives no credentials from this script. Codex may consult its
own configuration stores; --ignore-user-config is not a claim of auth-store isolation.
"""

from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import TypedDict, cast

SYNTHETIC_PROMPT = "XRAY_CAPTURE_SENTINEL_20261129. Reply XRAY_SYNTHETIC_OK. Do not call tools."
_MAX_BODY_BYTES = 16 * 1024 * 1024
_MAX_ITEMS = 4096


class SanitizedCapture(TypedDict):
    """Only safe, deliberately retained structure and redaction metadata."""

    request: dict[str, object]
    redaction: dict[str, object]


def _object(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError(f"{label} must be an object")
    return cast("dict[str, object]", value)


def _array(value: object, label: str) -> list[object]:
    if not isinstance(value, list) or len(value) > _MAX_ITEMS:
        raise ValueError(f"{label} must be a bounded array")
    return cast("list[object]", value)


def _text_evidence(text: str) -> dict[str, object]:
    encoded = text.encode("utf-8")
    return {
        "characters": len(text),
        "utf8_bytes": len(encoded),
        "sha256": hashlib.sha256(encoded).hexdigest(),
    }


def _masked(text: str) -> str:
    if text == SYNTHETIC_PROMPT:
        return text
    return f"[REDACTED {_text_evidence(text)['utf8_bytes']} UTF-8 bytes]"


def sanitize_request(data: object) -> SanitizedCapture:
    """Validate a Responses request and retain no arbitrary text or object keys.

    Lengths/fingerprints describe original content, not token counts. Only the
    exact synthetic prompt survives. Schemas, paths, identities and opaque media
    are discarded. This intentionally loses information and cannot be byte exact.
    """
    body = _object(data, "request")
    inputs = _array(body.get("input"), "input")
    tools = _array(body.get("tools", []), "tools")
    sanitized_items: list[dict[str, object]] = []
    evidence: list[dict[str, object]] = []
    for index, value in enumerate(inputs):
        item = _object(value, "input item")
        if item.get("type", "message") != "message":
            sanitized_items.append(
                {
                    "type": "message",
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "[REDACTED non-message input item]",
                        },
                    ],
                }
            )
            continue
        role = item.get("role", "user")
        if role not in ("system", "developer", "user", "assistant"):
            raise ValueError("message role is unsupported")
        raw_content = item.get("content", [])
        content_values = (
            [raw_content] if isinstance(raw_content, str) else _array(raw_content, "content")
        )
        content: list[dict[str, object]] = []
        for position, part in enumerate(content_values):
            block = (
                {"type": "input_text", "text": part}
                if isinstance(part, str)
                else _object(part, "content block")
            )
            text = block.get("text")
            if isinstance(text, str):
                evidence.append(
                    {
                        "pointer": f"/input/{index}/content/{position}",
                        **_text_evidence(text),
                    }
                )
                content.append({"type": "input_text", "text": _masked(text)})
            else:
                content.append(
                    {
                        "type": "input_text",
                        "text": "[REDACTED opaque content block; cost unknown]",
                    }
                )
        sanitized_items.append({"type": "message", "role": role, "content": content})
    sanitized_tools: list[dict[str, object]] = []
    for index, value in enumerate(tools):
        _object(value, "tool")
        sanitized_tools.append(
            {
                "type": "function",
                "name": f"redacted_tool_{index + 1}",
                "description": "[REDACTED tool description and schema]",
                "parameters": {"type": "object"},
            }
        )
    request: dict[str, object] = {
        "model": "xray-synthetic",
        "input": sanitized_items,
        "tools": sanitized_tools,
    }
    instructions = body.get("instructions")
    if instructions is not None:
        if not isinstance(instructions, str):
            raise ValueError("instructions must be text")
        request["instructions"] = _masked(instructions)
        evidence.append({"pointer": "/instructions", **_text_evidence(instructions)})
    return {
        "request": request,
        "redaction": {
            "redacted": True,
            "byte_identical": False,
            "method": "allowlisted_structure_exact_synthetic_prompt_only",
            "text_evidence": evidence,
            "original_input_items": len(inputs),
            "original_tool_count": len(tools),
            "original_token_count": None,
            "server_effective_context_complete": False,
        },
    }


def scripted_stream() -> bytes:
    """Return deterministic SSE output with no fabricated provider usage."""
    item: dict[str, object] = {
        "id": "msg_xray_synthetic",
        "type": "message",
        "role": "assistant",
        "status": "completed",
        "content": [
            {"type": "output_text", "text": "XRAY_SYNTHETIC_OK", "annotations": []},
        ],
    }
    response: dict[str, object] = {
        "id": "resp_xray_synthetic",
        "object": "response",
        "created_at": 0,
        "model": "xray-synthetic",
        "status": "in_progress",
        "output": [],
    }
    events: list[dict[str, object]] = [
        {"type": "response.created", "response": response},
        {
            "type": "response.output_item.added",
            "output_index": 0,
            "item": {**item, "status": "in_progress", "content": []},
        },
        {
            "type": "response.content_part.added",
            "item_id": item["id"],
            "output_index": 0,
            "content_index": 0,
            "part": {"type": "output_text", "text": "", "annotations": []},
        },
        {
            "type": "response.output_text.delta",
            "item_id": item["id"],
            "output_index": 0,
            "content_index": 0,
            "delta": "XRAY_SYNTHETIC_OK",
        },
        {
            "type": "response.output_text.done",
            "item_id": item["id"],
            "output_index": 0,
            "content_index": 0,
            "text": "XRAY_SYNTHETIC_OK",
        },
        {"type": "response.output_item.done", "output_index": 0, "item": item},
        {
            "type": "response.completed",
            "response": {**response, "status": "completed", "output": [item]},
        },
    ]
    return "".join(
        f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events
    ).encode()


def _handler(
    records: list[SanitizedCapture], receipts: list[dict[str, object]]
) -> type[http.server.BaseHTTPRequestHandler]:
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if self.path != "/v1/responses" or records or self.headers.get("Authorization"):
                self.send_error(400)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= _MAX_BODY_BYTES or self.headers.get("Content-Encoding"):
                    raise ValueError("unsupported body")
                raw = self.rfile.read(length)
                capture = sanitize_request(cast("object", json.loads(raw)))
            except (ValueError, UnicodeError):
                self.send_error(400)
                return
            records.append(capture)
            receipts.append(
                {
                    "path": "/v1/responses",
                    "raw_body_sha256": hashlib.sha256(raw).hexdigest(),
                    "raw_body_bytes": len(raw),
                    "authorization_present": False,
                    "content_encoding": None,
                    "synthetic_prompt_present": SYNTHETIC_PROMPT.encode() in raw,
                }
            )
            response = scripted_stream()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)

        def log_message(self, format: str, *args: object) -> None:
            pass

    return Handler


def _command(executable: str, cwd: Path, port: int) -> list[str]:
    provider = (
        '{name="XRay local scripted transport",base_url="http://127.0.0.1:'
        + str(port)
        + '/v1",wire_api="responses",requires_openai_auth=false,supports_websockets=false,'
        "request_max_retries=0,stream_max_retries=0}"
    )
    return [
        executable,
        "exec",
        "--ignore-user-config",
        "--ignore-rules",
        "--ephemeral",
        "--skip-git-repo-check",
        "-C",
        str(cwd),
        "-c",
        'model_provider="xray_local"',
        "-c",
        "model_providers.xray_local=" + provider,
        "-c",
        'model="xray-synthetic"',
        "-c",
        'web_search="disabled"',
        "-c",
        "features.apps=false",
        "--json",
        SYNTHETIC_PROMPT,
    ]


def _save(path: Path, value: dict[str, object]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=True, indent=2, allow_nan=False)
        stream.write("\n")


def _child_environment() -> dict[str, str]:
    """Pass runtime paths only; omit provider credentials, switches and secrets."""
    allowed = {
        "PATH",
        "PATHEXT",
        "SYSTEMROOT",
        "WINDIR",
        "COMSPEC",
        "TEMP",
        "TMP",
        "APPDATA",
        "LOCALAPPDATA",
        "USERPROFILE",
        "PROGRAMDATA",
        "PROGRAMFILES",
        "PROGRAMFILES(X86)",
        "PROCESSOR_ARCHITECTURE",
        "NUMBER_OF_PROCESSORS",
    }
    return {key: value for key, value in os.environ.items() if key.upper() in allowed}


def run_probe(output: Path, execute: bool = False) -> dict[str, object]:
    """Write a plan, or explicitly run a fresh CLI against a scripted local provider.

    Raw requests, stdout and stderr remain in memory. Redaction deliberately
    prevents analysis of original text. A successful transport test says nothing
    about real model quality, production billing, hooks or server transformations.
    Existing result files are never overwritten.
    """
    output.mkdir(parents=True, exist_ok=True)
    if any((output / name).exists() for name in ("probe.json", "request.redacted.json")):
        raise FileExistsError("probe output already contains artifacts")
    result: dict[str, object] = {
        "schema_version": 1,
        "experiment": "codex_local_scripted_transport",
        "retrieved_at": datetime.now(UTC).isoformat(),
        "status": "not_run",
        "real_cli_session": False,
        "cli_attempted": False,
        "cli_completed": False,
        "real_model_used": False,
        "provider_usage": None,
        "provider_cost_usd": None,
        "quality_change": None,
        "request_count": 0,
        "sources": [
            "https://learn.chatgpt.com/docs/auth#alternative-model-providers",
            "https://learn.chatgpt.com/docs/config-file/config-advanced",
        ],
        "limitations": [
            "Client transport only; provider-final context is unobservable.",
            "Redacted fixture is not byte-identical; token and quality evidence unavailable.",
            "No debug projection comparison: runtime/configuration may differ.",
            "No credentials supplied; CLI internal auth-store reads are not audited.",
            "Host policy/startup rules can still apply despite ignore-user-config.",
        ],
    }
    if not execute:
        result["next_command"] = "python tools/probe_codex.py --output NEW_DIRECTORY --run-real-cli"
        _save(output / "probe.json", result)
        return result
    executable = shutil.which("codex")
    if executable is None:
        result["status"] = "cli_unavailable"
        _save(output / "probe.json", result)
        return result
    records: list[SanitizedCapture] = []
    receipts: list[dict[str, object]] = []
    env = _child_environment()
    server: http.server.ThreadingHTTPServer | None = None
    worker: threading.Thread | None = None
    stage = "listener"
    started = time.perf_counter()
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _handler(records, receipts))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        stage = "cli"
        with tempfile.TemporaryDirectory(prefix="context-xray-probe-") as temporary:
            cwd = Path(temporary)
            (cwd / "AGENTS.md").write_text(
                "Synthetic transport experiment. Do not call tools.\n", encoding="utf-8"
            )
            version = subprocess.run(
                [executable, "--version"],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
                env=env,
                cwd=cwd,
            )
            version_text = version.stdout.strip()
            result["environment_version"] = (
                version_text
                if version_text.startswith("codex-cli ") and len(version_text) < 60
                else "unknown"
            )
            result.update({"cli_attempted": True, "real_cli_session": None})
            completed = subprocess.run(
                _command(executable, cwd, server.server_port),
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=40,
                env=env,
                cwd=cwd,
            )
            result.update(
                {
                    "real_cli_session": True,
                    "cli_completed": True,
                    "exit_code": completed.returncode,
                    "scripted_answer_rendered": "XRAY_SYNTHETIC_OK" in completed.stdout,
                    "stdout_bytes": len(completed.stdout.encode()),
                    "stderr_bytes": len(completed.stderr.encode()),
                    "status": "captured"
                    if records and completed.returncode == 0
                    else "capture_failed",
                }
            )
    except subprocess.TimeoutExpired:
        result["status"] = "timeout"
    except OSError as error:
        result.update(
            {
                "status": "runtime_error",
                "error_type": type(error).__name__,
                "error_stage": stage,
            }
        )
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        if worker is not None:
            worker.join(timeout=2)
    result.update(
        {
            "elapsed_seconds": round(time.perf_counter() - started, 6),
            "request_count": len(records),
            "receipts": receipts,
        }
    )
    if records:
        result["real_cli_session"] = True
        _save(output / "request.redacted.json", records[0]["request"])
        result["redaction"] = records[0]["redaction"]
        result["fixture"] = "request.redacted.json"
    _save(output / "probe.json", result)
    return result


def main() -> int:
    """Run the explicitly selected local diagnostic experiment."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--run-real-cli",
        action="store_true",
        help="Run installed CLI with a local scripted provider; no model",
    )
    args = parser.parse_args()
    try:
        result = run_probe(args.output, execute=args.run_real_cli)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Probe could not write artifacts ({type(error).__name__}).\n")
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["status"] in ("not_run", "captured") else 1


if __name__ == "__main__":
    raise SystemExit(main())
