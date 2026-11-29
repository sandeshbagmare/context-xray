"""Contracts for the opt-in real-CLI, scripted-provider capture experiment."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import cast
from unittest.mock import patch

from tools import probe_codex


class ProbeContractTests(unittest.TestCase):
    """Protect privacy and honest capture claims without starting a model."""

    def test_default_is_a_plan_without_cli_or_listener(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "probe"
            with (
                patch("subprocess.run", side_effect=AssertionError("CLI started")),
                patch(
                    "http.server.ThreadingHTTPServer",
                    side_effect=AssertionError("listener started"),
                ),
            ):
                result = probe_codex.run_probe(output)
            self.assertEqual(result["status"], "not_run")
            self.assertFalse(result["real_model_used"])
            self.assertIsNone(result["provider_usage"])
            self.assertEqual(json.loads((output / "probe.json").read_text())["status"], "not_run")

    def test_redaction_drops_private_values_and_schema_keys(self) -> None:
        secret = "PRIVATE_PATH_C:/private/credential.txt"
        body = {
            "model": "xray-synthetic",
            "instructions": secret,
            "input": [
                {
                    "type": "message",
                    "role": "developer",
                    "content": [
                        {"type": "input_text", "text": secret},
                        {"type": "input_image", "image_url": secret},
                    ],
                }
            ],
            "tools": [
                {
                    "type": "function",
                    "name": secret,
                    "description": secret,
                    "parameters": {
                        "type": "object",
                        "properties": {secret: {"type": "string"}},
                    },
                }
            ],
            "client_metadata": {secret: secret},
            "unknown": secret,
        }
        result = probe_codex.sanitize_request(body)
        rendered = json.dumps(result)
        self.assertNotIn(secret, rendered)
        request = result["request"]
        inputs = cast("list[dict[str, object]]", request["input"])
        self.assertEqual(inputs[0]["role"], "developer")
        self.assertEqual(len(cast("list[object]", request["tools"])), 1)
        self.assertTrue(result["redaction"]["redacted"])
        self.assertFalse(result["redaction"]["byte_identical"])

    def test_only_exact_synthetic_prompt_is_preserved(self) -> None:
        prompt = probe_codex.SYNTHETIC_PROMPT
        result = probe_codex.sanitize_request(
            {
                "input": [
                    {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": prompt}],
                    },
                    {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": prompt + " SECRET"}],
                    },
                ],
                "tools": [],
            }
        )
        rendered = json.dumps(result)
        self.assertIn(prompt, rendered)
        self.assertNotIn("SECRET", rendered)

    def test_malformed_payloads_fail_without_copying_values(self) -> None:
        malformed: tuple[object, ...] = (
            None,
            [],
            {"input": "private"},
            {"input": ["private"]},
            {"input": [{"content": 42}]},
            {"input": [], "tools": "private"},
        )
        for body in malformed:
            with self.subTest(body=body):
                with self.assertRaises(ValueError) as error:
                    probe_codex.sanitize_request(body)
                self.assertNotIn("private", str(error.exception))

    def test_output_does_not_overwrite_existing_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            original = output / "probe.json"
            original.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                probe_codex.run_probe(output)
            self.assertEqual(original.read_text(), "keep")

    def test_scripted_stream_has_response_items_and_completion(self) -> None:
        stream = probe_codex.scripted_stream().decode("utf-8")
        events = [json.loads(line[6:]) for line in stream.splitlines() if line.startswith("data: ")]
        names = [event["type"] for event in events]
        self.assertIn("response.output_item.added", names)
        self.assertIn("response.output_text.delta", names)
        self.assertIn("response.output_item.done", names)
        self.assertEqual(names[-1], "response.completed")
        self.assertIsNone(events[-1]["response"].get("usage"))

    def test_child_environment_does_not_forward_credential_variables(self) -> None:
        with patch.dict(
            "os.environ",
            {
                "PATH": "test-path",
                "ANTHROPIC_API_KEY": "secret-one",
                "AWS_SECRET_ACCESS_KEY": "secret-two",
                "UNKNOWN_KEY": "secret-three",
            },
            clear=True,
        ):
            env = probe_codex._child_environment()
        self.assertEqual(env, {"PATH": "test-path"})

    def test_listener_failure_is_recorded_without_starting_cli(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "failed-listener"
            with (
                patch("shutil.which", return_value="codex"),
                patch(
                    "http.server.ThreadingHTTPServer",
                    side_effect=PermissionError("private error"),
                ),
                patch("subprocess.run", side_effect=AssertionError("CLI started")),
            ):
                result = probe_codex.run_probe(output, execute=True)
            self.assertEqual(result["status"], "runtime_error")
            self.assertEqual(result["error_stage"], "listener")
            self.assertNotIn("private error", json.dumps(result))
            self.assertTrue((output / "probe.json").is_file())

    def test_timeout_records_attempt_without_claiming_no_session(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch("shutil.which", return_value="codex"),
                patch("http.server.ThreadingHTTPServer"),
                patch(
                    "subprocess.run",
                    side_effect=[
                        subprocess.CompletedProcess(["codex"], 0, "codex-cli 0.172.0", ""),
                        subprocess.TimeoutExpired("codex", 40),
                    ],
                ),
            ):
                result = probe_codex.run_probe(Path(directory), execute=True)
            self.assertEqual(result["status"], "timeout")
            self.assertTrue(result["cli_attempted"])
            self.assertFalse(result["cli_completed"])
            self.assertIsNone(result["real_cli_session"])


if __name__ == "__main__":
    unittest.main()
