"""Independently authored capture trust-boundary regressions, using synthetic data."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from context_xray.capture import inventory, load_capture, parse_request
from context_xray.models import Capture, Segment
from context_xray.report import build_report


def serialized_trace() -> dict[str, object]:
    """Build JSON, rather than relying on dataclass tuples at the import boundary."""
    value: dict[str, object] = json.loads(
        json.dumps(
            asdict(
                Capture(
                    "generic",
                    "partial-trace",
                    (Segment("s", "user", "excerpt", "#/trace/text"),),
                    ("Synthetic partial trace.",),
                )
            )
        )
    )
    return value


class AttributionBoundaryTests(unittest.TestCase):
    def test_request_source_strings_cannot_cause_file_reads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            private = Path(directory) / "private.txt"
            private.write_text("SYNTHETIC PRIVATE SENTINEL", encoding="utf-8")
            body = {
                "input": [{"role": "developer", "content": "visible\r\nsecond line"}],
                "source": str(private),
                "file_path": str(private),
                "vendor/~source": {"source": str(private)},
            }
            with patch.object(Path, "open", side_effect=AssertionError("request read a file")):
                captured = parse_request(body)
            self.assertFalse(any("PRIVATE SENTINEL" in item.text for item in captured.segments))
            by_source = {item.source: item for item in captured.segments}
            self.assertEqual(by_source["#/input/0/content"].kind, "developer")
            self.assertEqual(by_source["#/input/0/content"].text, "visible\r\nsecond line")
            self.assertEqual(
                json.loads(by_source["#/vendor~1~0source"].text), {"source": str(private)}
            )
            self.assertTrue(all(item.source.startswith("#/") for item in captured.segments))

    def test_duplicate_literals_keep_distinct_request_coordinates(self) -> None:
        captured = parse_request(
            {
                "messages": [
                    {"role": "system", "content": "same\r\ntext"},
                    {"role": "user", "content": "same\r\ntext"},
                ]
            }
        )
        self.assertEqual(
            {item.source for item in captured.segments},
            {"#/messages/0/content", "#/messages/1/content"},
        )
        self.assertEqual(len({item.id for item in captured.segments}), 2)
        self.assertEqual({item.kind for item in captured.segments}, {"system", "user"})

    def test_nested_duplicate_json_keys_are_rejected_after_escape_decoding(self) -> None:
        raw = '{"messages":[{"role":"user","content":"a","\\u0063ontent":"b"}]}'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic.json"
            path.write_text(raw, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_capture(path)

    def test_media_server_history_and_unknown_fields_remain_limited(self) -> None:
        captured = parse_request(
            {
                "previous_response_id": "resp_synthetic",
                "input": [
                    {
                        "type": "message",
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": "Describe this"},
                            {"type": "input_image", "image_url": "https://invalid.example/image"},
                            {"type": "future_content", "opaque": "visible future payload"},
                        ],
                    },
                    {"type": "item_reference", "id": "msg_synthetic"},
                ],
            }
        )
        limitations = " ".join(captured.limitations).lower()
        self.assertIn("history", limitations)
        self.assertIn("media", limitations)
        self.assertFalse(captured.effective_context_complete)
        self.assertTrue(
            any(
                "visible future payload" in item.text
                for item in captured.segments
                if item.kind == "opaque"
            )
        )
        report = build_report(captured, (), ())
        accounting = report["token_accounting"]
        costs = report["costs"]
        self.assertIsInstance(accounting, dict)
        self.assertIsInstance(costs, dict)
        assert isinstance(accounting, dict)
        assert isinstance(costs, dict)
        for key in (
            "provider_usage_tokens",
            "unknown_media_tokens",
            "observed_request_tokens_saved",
        ):
            self.assertIsNone(accounting[key], key)
        for key in ("provider_dollars", "skill_catalog_tokens", "net_savings_dollars"):
            self.assertIsNone(costs[key], key)

    def test_imported_excerpt_cannot_verify_complete_body(self) -> None:
        captured = parse_request({"messages": [{"role": "user", "content": "copied excerpt"}]})
        self.assertFalse(captured.payload_complete)

    def test_partial_trace_cannot_claim_complete_payload(self) -> None:
        body = serialized_trace()
        body["payload_complete"] = True
        with self.assertRaises(ValueError):
            parse_request(body)

    def test_serialized_client_excerpt_cannot_bypass_completeness_verification(self) -> None:
        body = serialized_trace()
        body.update(level="client-request", payload_complete=True, limitations=[])
        with self.assertRaises(ValueError):
            parse_request(body)

    def test_imported_capture_cannot_claim_provider_final_completeness(self) -> None:
        body = serialized_trace()
        body["effective_context_complete"] = True
        with self.assertRaises(ValueError):
            parse_request(body)
        with self.assertRaises(ValueError):
            Capture("generic", "client-request", (), (), effective_context_complete=True)

    def test_serialized_excerpt_cannot_remove_unknown_context_limitations(self) -> None:
        body = serialized_trace()
        body["limitations"] = []
        captured = parse_request(body)
        limitations = " ".join(captured.limitations).lower()
        self.assertIn("unverified", limitations)
        self.assertIn("provider", limitations)

    def test_capture_timestamps_must_be_valid_utc_when_present(self) -> None:
        for timestamp in (
            "not-a-time",
            "2026-11-29",
            "2026-11-29T25:00:00Z",
            "2026-11-29T12:00:00+05:30",
        ):
            with self.subTest(timestamp=timestamp):
                body = serialized_trace()
                body["captured_at"] = timestamp
                with self.assertRaises(ValueError):
                    parse_request(body)

    def test_malformed_known_discriminators_and_identifiers_fail_visibly(self) -> None:
        bodies = {
            "numeric tool type": {"messages": [], "tools": [{"type": 9}]},
            "empty legacy function": {"messages": [], "functions": [{}]},
            "numeric input type": {"input": [{"type": 7, "payload": "opaque"}]},
            "invalid conversation": {"input": "hello", "conversation": 9},
            "missing referenced item": {"input": [{"type": "item_reference"}]},
            "malformed function call": {
                "input": [
                    {
                        "type": "function_call",
                        "name": 9,
                        "arguments": [],
                    }
                ]
            },
        }
        for name, body in bodies.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                parse_request(body)

    def test_multicall_envelopes_do_not_become_a_single_request(self) -> None:
        for key in ("calls", "events", "requests", "prompts"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                parse_request({"messages": [], key: [{"messages": []}, {"messages": []}]})


class InventoryBoundaryTests(unittest.TestCase):
    def test_selecting_an_excluded_directory_cannot_bypass_secret_exclusions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / ".aws"
            root.mkdir()
            (root / "AGENTS.md").write_text("SYNTHETIC PRIVATE SENTINEL", encoding="utf-8")
            with self.assertRaises(ValueError):
                inventory(root)

    @unittest.skipUnless(os.name == "nt", "case-insensitive Windows exclusion boundary")
    def test_case_variants_of_secret_and_history_directories_are_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (".AWS", ".SSH", "HISTORY", "Node_Modules", "appdata"):
                candidate = root / name / "AGENTS.md"
                candidate.parent.mkdir()
                candidate.write_text("SYNTHETIC SENSITIVE SENTINEL", encoding="utf-8")
            (root / "AGENTS.md").write_text("visible project guidance", encoding="utf-8")
            captured = inventory(root)
            self.assertEqual({item.source for item in captured.segments}, {"AGENTS.md"})
            self.assertFalse(any("SENSITIVE SENTINEL" in item.text for item in captured.segments))

    @unittest.skipUnless(os.name == "nt", "case-insensitive Windows candidate paths")
    def test_candidate_case_variants_preserve_literal_relative_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources = {
                "agents.md": "synthetic guidance",
                ".GITHUB/instructions/rule.INSTRUCTIONS.MD": "synthetic scoped guidance",
                ".AGENTS/SKILLS/example/skill.md": "synthetic skill",
            }
            for source, text in sources.items():
                candidate = root / source
                candidate.parent.mkdir(parents=True, exist_ok=True)
                candidate.write_text(text, encoding="utf-8")
            self.assertTrue((root / "AGENTS.md").exists())
            captured = inventory(root)
            self.assertEqual({item.source: item.text for item in captured.segments}, sources)
            self.assertEqual(
                next(item.kind for item in captured.segments if item.source.endswith("skill.md")),
                "skill",
            )

    def test_junction_ancestor_cannot_redirect_inventory_or_capture_reads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            outside = base / "outside"
            child = outside / "child"
            child.mkdir(parents=True)
            (child / "AGENTS.md").write_text("SYNTHETIC OUTSIDE SENTINEL", encoding="utf-8")
            (child / "request.json").write_text('{"input":"outside"}', encoding="utf-8")
            link = base / "linked"
            try:
                os.symlink(outside, link, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    raise
                result = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                    capture_output=True,
                    check=False,
                )
                if result.returncode:
                    self.skipTest("directory links unavailable")
            try:
                with self.assertRaises(ValueError):
                    inventory(link / "child")
                with self.assertRaises(ValueError):
                    load_capture(link / "child" / "request.json")
            finally:
                if link.is_symlink():
                    link.unlink()
                else:
                    link.rmdir()


if __name__ == "__main__":
    unittest.main()
