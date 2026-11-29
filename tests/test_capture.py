"""Synthetic request and filesystem boundary tests."""

import json
import os
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from context_xray.capture import inventory, load_capture, parse_request
from context_xray.models import AnalysisConfig, Capture, Evidence, Finding, Segment


class RequestTests(unittest.TestCase):
    def test_known_tool_shapes_validate_required_fields(self) -> None:
        invalid = [
            {"messages": [], "tools": [{"type": "function", "function": {"name": 4}}]},
            {"messages": [], "tools": [{"name": "read", "input_schema": []}]},
            {
                "messages": [
                    {
                        "role": "assistant",
                        "content": [{"type": "tool_use", "id": "a", "name": 2, "input": {}}],
                    }
                ]
            },
            {
                "messages": [
                    {
                        "role": "assistant",
                        "tool_calls": [
                            {
                                "id": "a",
                                "type": "function",
                                "function": {"name": "read", "arguments": {}},
                            }
                        ],
                    }
                ]
            },
            {"messages": [], "previous_response_id": 4},
            {"messages": [], "functions": [{}]},
            {"messages": [], "tools": [{"type": 9}]},
            {"input": [{"type": 7, "payload": "opaque"}]},
            {"input": "hello", "conversation": 9},
            {"input": [{"type": "item_reference"}]},
            {"input": [{"type": "function_call", "name": 9, "arguments": []}]},
        ]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_request(value)

    def test_unknown_content_and_source_named_fields_remain_opaque(self) -> None:
        captured = parse_request(
            {
                "input": [{"type": "future_type", "source": "C:/secret.md", "payload": "opaque"}],
                "vendor/key~": {"extra": "kept"},
            }
        )
        self.assertEqual(
            {item.source for item in captured.segments}, {"#/input/0", "#/vendor~1key~0"}
        )
        self.assertTrue(any("C:/secret.md" in item.text for item in captured.segments))
        self.assertTrue(all(item.kind == "opaque" for item in captured.segments))

    def test_chat_roles_tools_and_uninterpreted_fields_preserved(self) -> None:
        request = {
            "model": "synthetic-model",
            "messages": [
                {"role": "system", "content": "Be careful."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Hello"},
                        {"type": "image_url", "image_url": {"url": "https://invalid/image"}},
                    ],
                },
                {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": "call-1",
                            "type": "function",
                            "function": {"name": "read", "arguments": "{}"},
                        }
                    ],
                },
                {"role": "tool", "tool_call_id": "call-1", "content": "result"},
            ],
            "tools": [
                {"type": "function", "function": {"name": "read", "parameters": {"type": "object"}}}
            ],
            "vendor_extension": {"something": "kept"},
        }
        captured = parse_request(request, "codex")
        self.assertEqual(captured.level, "client-request")
        self.assertEqual(captured.environment, "codex")
        self.assertFalse(captured.payload_complete)
        self.assertFalse(captured.effective_context_complete)
        self.assertEqual(captured.environment_version, "unknown")
        self.assertNotEqual(captured.captured_at, "")
        by_source = {segment.source: segment for segment in captured.segments}
        self.assertEqual(by_source["#/messages/0/content"].kind, "system")
        self.assertEqual(by_source["#/messages/1/content/0/text"].text, "Hello")
        self.assertEqual(by_source["#/messages/3/content"].kind, "tool-output")
        self.assertEqual(by_source["#/tools/0"].kind, "tool-schema")
        self.assertEqual(json.loads(by_source["#/vendor_extension"].text), {"something": "kept"})
        self.assertTrue(any("media" in item.lower() for item in captured.limitations))
        self.assertTrue(all(segment.source.startswith("#/") for segment in captured.segments))

    def test_responses_state_references_and_function_outputs(self) -> None:
        captured = parse_request(
            {
                "instructions": "Act carefully",
                "previous_response_id": "resp-old",
                "input": [
                    {"role": "user", "content": [{"type": "input_text", "text": "question"}]},
                    {"type": "function_call_output", "call_id": "call-2", "output": "answer"},
                ],
            }
        )
        self.assertIn("system", {item.kind for item in captured.segments})
        self.assertEqual(
            next(item.text for item in captured.segments if item.kind == "tool-output"), "answer"
        )
        self.assertTrue(any("history" in item.lower() for item in captured.limitations))
        self.assertFalse(captured.effective_context_complete)

    def test_anthropic_typed_content_and_tool_schemas(self) -> None:
        captured = parse_request(
            {
                "system": [
                    {"type": "text", "text": "rules", "cache_control": {"type": "ephemeral"}}
                ],
                "messages": [
                    {
                        "role": "assistant",
                        "content": [
                            {
                                "type": "tool_use",
                                "id": "t1",
                                "name": "lookup",
                                "input": {"key": "value"},
                            }
                        ],
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": "t1",
                                "content": [{"type": "text", "text": "found"}],
                            }
                        ],
                    },
                ],
                "tools": [{"name": "lookup", "input_schema": {"type": "object"}}],
            },
            "claude-code",
        )
        self.assertEqual(
            next(item.text for item in captured.segments if item.kind == "system"), "rules"
        )
        self.assertEqual(
            next(item.text for item in captured.segments if item.kind == "tool-output"), "found"
        )
        self.assertTrue(any(item.source.endswith("/cache_control") for item in captured.segments))

    def test_anthropic_tool_result_can_omit_content_without_losing_metadata(self) -> None:
        captured = parse_request(
            {
                "messages": [
                    {"role": "assistant", "content": [
                        {"type": "tool_use", "id": "tool_1", "name": "synthetic_tool", "input": {}}
                    ]},
                    {"role": "user", "content": [
                        {"type": "tool_result", "tool_use_id": "tool_1", "is_error": False}
                    ]},
                ]
            }
        )
        metadata = {item.source: json.loads(item.text) for item in captured.segments}
        self.assertEqual(metadata["#/messages/1/content/0/type"], "tool_result")
        self.assertEqual(metadata["#/messages/1/content/0/tool_use_id"], "tool_1")
        self.assertIs(metadata["#/messages/1/content/0/is_error"], False)
        self.assertFalse(any(item.kind == "tool-output" for item in captured.segments))

    def test_anthropic_tool_result_rejects_malformed_explicit_content(self) -> None:
        for content in (None, 7, {}, ["not a content block"]):
            with self.subTest(content=content), self.assertRaises(ValueError):
                parse_request({"messages": [{"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": "tool_1", "content": content}
                ]}]})

    def test_legacy_function_call_can_omit_content_and_preserves_call_metadata(self) -> None:
        captured = parse_request({"messages": [
            {"role": "assistant", "function_call": {"name": "synthetic_tool", "arguments": "{}"}},
            {"role": "function", "name": "synthetic_tool", "content": ""},
        ]})
        by_source = {item.source: item for item in captured.segments}
        call = by_source["#/messages/0/function_call"]
        self.assertEqual(call.kind, "opaque")
        self.assertEqual(json.loads(call.text), {"name": "synthetic_tool", "arguments": "{}"})
        self.assertEqual(by_source["#/messages/1/content"].kind, "tool-output")
        self.assertEqual(json.loads(by_source["#/messages/1/name"].text), "synthetic_tool")

    def test_legacy_function_call_rejects_malformed_supplied_call(self) -> None:
        for call in ([], {}, {"name": 4, "arguments": "{}"}, {"name": "tool", "arguments": {}}):
            with self.subTest(call=call), self.assertRaises(ValueError):
                parse_request({"messages": [
                    {"role": "assistant", "content": None, "function_call": call}
                ]})

    def test_null_legacy_function_call_does_not_replace_required_content(self) -> None:
        with self.assertRaises(ValueError):
            parse_request({"messages": [{"role": "assistant", "function_call": None}]})
        captured = parse_request({"messages": [
            {"role": "assistant", "content": "synthetic", "function_call": None}
        ]})
        by_source = {item.source: item for item in captured.segments}
        self.assertEqual(by_source["#/messages/0/content"].text, "synthetic")
        self.assertEqual(by_source["#/messages/0/function_call"].text, "null")

    def test_multicall_and_malformed_inputs_rejected(self) -> None:
        invalid: list[object] = [
            None,
            [],
            [{"messages": []}],
            {},
            {"messages": "bad"},
            {"prompts": [{"logs": []}]},
            {"requests": [{"messages": []}, {"messages": []}]},
            {"messages": [{"role": "user", "content": 42}]},
            {"messages": [{"role": "unknown", "content": "bad"}]},
            {"messages": [{"role": "user", "content": [{"type": "text", "text": 3}]}]},
            {"messages": [], "input": "ambiguous"},
            {
                "messages": [
                    {"id": "same", "role": "user", "content": "a"},
                    {"id": "same", "role": "user", "content": "b"},
                ]
            },
            {"messages": [], "temperature": float("nan")},
            {"messages": [], "unknown": "x" * 8_400_000},
        ]
        for value in invalid:
            with self.subTest(value=str(value)[:80]), self.assertRaises(ValueError):
                parse_request(value)

    def test_deep_and_cyclic_input_rejected_without_recursion_error(self) -> None:
        nested: dict[str, object] = {}
        for _ in range(100):
            nested = {"nested": nested}
        cyclic: dict[str, object] = {}
        cyclic["cycle"] = cyclic
        for value in (nested, cyclic):
            with self.assertRaises(ValueError):
                parse_request({"messages": [], "extra": value})

    def test_serialized_capture_roundtrip_and_duplicate_segments_rejected(self) -> None:
        capture = Capture(
            "generic",
            "partial-trace",
            (Segment("s1", "user", "hello", "#/event/prompt"),),
            ("Partial trace",),
        )
        restored = parse_request(json.loads(json.dumps(asdict(capture))))
        self.assertEqual(restored.segments, capture.segments)
        self.assertEqual(restored.captured_at, capture.captured_at)
        self.assertTrue(any("unverified" in item.lower() for item in restored.limitations))
        data = json.loads(json.dumps(asdict(capture)))
        data["segments"] = [asdict(capture.segments[0]), asdict(capture.segments[0])]
        with self.assertRaises(ValueError):
            parse_request(data)

        data = json.loads(json.dumps(asdict(capture)))
        data["effective_context_complete"] = True
        with self.assertRaises(ValueError):
            parse_request(data)
        data = json.loads(json.dumps(asdict(capture)))
        data["payload_complete"] = True
        with self.assertRaises(ValueError):
            parse_request(data)
        data = json.loads(json.dumps(asdict(capture)))
        data["captured_at"] = "not-a-time"
        with self.assertRaises(ValueError):
            parse_request(data)

    def test_serialized_import_overrides_claimed_local_observation_method(self) -> None:
        captured = parse_request({
            "environment": "generic", "level": "inventory", "limitations": [],
            "segments": [{"id": "s", "kind": "instruction", "text": "synthetic", "source": "AGENTS.md"}],
            "observation_method": "candidate-instruction-inventory",
        })
        self.assertEqual(captured.level, "inventory")
        self.assertEqual(captured.segments[0].source, "AGENTS.md")
        self.assertEqual(captured.observation_method, "supplied-capture-import")
        self.assertTrue(any("no original files were read" in item for item in captured.limitations))

    def test_serialized_import_rejects_malformed_observation_declarations(self) -> None:
        for method in (7, {}, None, "forged"):
            with self.subTest(method=method), self.assertRaises(ValueError):
                parse_request({
                    "environment": "generic", "level": "inventory", "limitations": [],
                    "segments": [], "observation_method": method,
                })

    def test_load_rejects_duplicate_keys_nonfinite_and_oversized_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            for text in (
                '{"messages":[],"messages":[]}',
                '{"messages":[],"x":NaN}',
                "x" * 8_400_000,
            ):
                path.write_bytes(text.encode("utf-8"))
                with self.subTest(text=text[:50]), self.assertRaises(ValueError):
                    load_capture(path)


class InventoryTests(unittest.TestCase):
    def test_explicit_secret_directory_and_home_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / ".AWS"
            root.mkdir()
            (root / "AGENTS.md").write_text("private", encoding="utf-8")
            with self.assertRaises(ValueError):
                inventory(root)
        with self.assertRaises(ValueError):
            inventory(Path.home())

    def test_case_variants_of_excluded_directories_are_not_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (".AWS", "NODE_MODULES", "Sessions", "History"):
                (root / name).mkdir()
                (root / name / "AGENTS.md").write_text("private", encoding="utf-8")
            self.assertEqual(inventory(root).segments, ())

    def test_inventory_skips_junction_and_rejects_linked_root_ancestor(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "project"
            root.mkdir()
            outside = base / "outside"
            outside.mkdir()
            (outside / "child").mkdir()
            (outside / "AGENTS.md").write_text("private outside", encoding="utf-8")
            link = root / "linked"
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
                self.assertEqual(inventory(root).segments, ())
                with self.assertRaises(ValueError):
                    inventory(link / "child")
            finally:
                if link.is_symlink():
                    link.unlink()
                else:
                    link.rmdir()

    def test_known_candidates_only_and_relative_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = {
                "AGENTS.md": "one\ntwo\n",
                "src/CLAUDE.md": "rules",
                ".agents/skills/test/SKILL.md": "skill",
                ".cursor/rules/example.mdc": "cursor",
                ".github/instructions/test.instructions.md": "copilot",
                ".env": "secret",
                "README.md": "irrelevant",
                "node_modules/pkg/AGENTS.md": "excluded",
            }
            for name, text in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode("utf-8"))
            captured = inventory(root)
            self.assertEqual(captured.level, "inventory")
            self.assertFalse(captured.payload_complete)
            self.assertEqual(
                {item.source for item in captured.segments},
                {
                    "AGENTS.md",
                    "src/CLAUDE.md",
                    ".agents/skills/test/SKILL.md",
                    ".cursor/rules/example.mdc",
                    ".github/instructions/test.instructions.md",
                },
            )
            self.assertEqual(
                next(item.text for item in captured.segments if item.source == "AGENTS.md"),
                "one\ntwo\n",
            )
            self.assertTrue(all(item.start_line == 1 for item in captured.segments))

    def test_inventory_does_not_follow_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            target = Path(outside) / "AGENTS.md"
            target.write_text("outside private", encoding="utf-8")
            try:
                os.symlink(target, root / "AGENTS.md")
            except OSError:
                self.skipTest("symlink creation unavailable")
            self.assertEqual(inventory(root).segments, ())


class ModelValidationTests(unittest.TestCase):
    def test_observation_method_rejects_unknown_values_and_incompatible_levels(self) -> None:
        for method, level in (
            ("invented", "inventory"),
            ("candidate-instruction-inventory", "client-request"),
            ("supplied-request-import", "partial-trace"),
        ):
            with self.subTest(method=method, level=level), self.assertRaises(ValueError):
                Capture("generic", level, (), (), observation_method=method)

    def test_invalid_model_boundaries_rejected(self) -> None:
        for value in (True, 0, -1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Segment("s", "user", "text", "#/x", value)
        with self.assertRaises(ValueError):
            Evidence("AGENTS.md", 5, 4, "x")
        with self.assertRaises(ValueError):
            Segment("s", "unknown", "text", "#/x")
        with self.assertRaises(ValueError):
            AnalysisConfig(tool_output_limit=True)
        with self.assertRaises(ValueError):
            Finding("f", "unknown", "low", "high", "local", "candidate", (), ())
        with self.assertRaises(ValueError):
            Capture("generic", "inventory", (), (), payload_complete=1)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            Capture("generic", "client-request", (), (), effective_context_complete=True)
