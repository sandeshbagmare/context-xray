"""Synthetic cache contract tests; no private captures or provider calls."""

from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from context_xray import analyzers, cache, tokens
from context_xray.models import AnalysisConfig, Capture, Finding, Segment


class CacheTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.directory = self.root / "cache"
        paragraph = "Keep the required audit trail for every reviewed source change."
        self.capture = Capture(
            environment="generic",
            level="inventory",
            segments=(
                Segment("rules", "instruction", paragraph + "\n\n" + paragraph, "AGENTS.md"),
            ),
            limitations=("Synthetic inventory only.",),
        )

    def _entry(self) -> Path:
        return self.directory / (cache.cache_key(self.capture, self.root) + ".json")

    def _populate(self) -> tuple[Finding, ...]:
        findings = cache.analyze_cached(self.capture, self.directory, self.root)
        self.assertTrue(any(item.analyzer == "duplicate" for item in findings))
        return findings

    def test_unchanged_capture_reuses_validated_findings(self) -> None:
        findings = self._populate()
        with patch.object(analyzers, "analyze", side_effect=AssertionError("recomputed")):
            self.assertEqual(
                cache.analyze_cached(self.capture, self.directory, self.root), findings
            )

    def test_empty_skill_evidence_is_valid_and_reusable(self) -> None:
        capture = replace(
            self.capture,
            segments=(Segment("empty", "skill", "", "skills/empty/SKILL.md"),),
        )
        findings = cache.analyze_cached(capture, self.directory, self.root)
        self.assertTrue(any(item.analyzer == "routing" for item in findings))
        with patch.object(analyzers, "analyze", side_effect=AssertionError("recomputed")):
            self.assertEqual(cache.analyze_cached(capture, self.directory, self.root), findings)

    def test_key_uses_full_capture_structure_not_only_text(self) -> None:
        key = cache.cache_key(self.capture, self.root)
        segment = self.capture.segments[0]
        variants = (
            replace(self.capture, environment="codex"),
            replace(self.capture, level="partial-trace"),
            replace(self.capture, request_id="second-call"),
            replace(self.capture, environment_version="next"),
            replace(self.capture, parser_version="next"),
            replace(self.capture, limitations=("Different known limitations.",)),
            replace(self.capture, segments=(replace(segment, kind="tool-output"),)),
            replace(self.capture, segments=(replace(segment, source="other.md"),)),
            replace(self.capture, segments=(replace(segment, start_line=9),)),
        )
        for variant in variants:
            with self.subTest(variant=variant):
                self.assertNotEqual(cache.cache_key(variant, self.root), key)

    def test_key_includes_client_request_payload_completeness(self) -> None:
        incomplete = replace(self.capture, level="client-request")
        complete = replace(incomplete, payload_complete=True)
        self.assertNotEqual(
            cache.cache_key(incomplete, self.root),
            cache.cache_key(complete, self.root),
        )

    def test_key_preserves_segment_order(self) -> None:
        left = self.capture.segments[0]
        right = Segment("second", "user", "A separate instruction.", "#/messages/1")
        original = replace(self.capture, segments=(left, right))
        reversed_capture = replace(self.capture, segments=(right, left))
        self.assertNotEqual(
            cache.cache_key(original, self.root),
            cache.cache_key(reversed_capture, self.root),
        )

    def test_key_includes_config_root_analyzer_and_count_versions(self) -> None:
        key = cache.cache_key(self.capture, self.root)
        self.assertNotEqual(key, cache.cache_key(self.capture, self.root, AnalysisConfig(1, 40)))
        self.assertNotEqual(key, cache.cache_key(self.capture, self.root, AnalysisConfig(4000, 1)))
        self.assertNotEqual(key, cache.cache_key(self.capture, self.root / "elsewhere"))
        with patch.object(analyzers, "ANALYZER_VERSION", "next"):
            self.assertNotEqual(key, cache.cache_key(self.capture, self.root))
        with patch.object(tokens, "COUNT_METHOD", "different-offline-method"):
            self.assertNotEqual(key, cache.cache_key(self.capture, self.root))

    def test_deleted_reference_invalidates_unchanged_capture(self) -> None:
        target = self.root / "guide.md"
        target.write_text("Synthetic guide.", encoding="utf-8")
        capture = replace(
            self.capture,
            segments=(
                Segment("link", "instruction", "Read [guide](guide.md#usage).", "AGENTS.md"),
            ),
        )
        key = cache.cache_key(capture, self.root)
        before = cache.analyze_cached(capture, self.directory, self.root)
        self.assertFalse(any(item.analyzer == "stale-reference" for item in before))
        target.unlink()
        self.assertNotEqual(key, cache.cache_key(capture, self.root))
        after = cache.analyze_cached(capture, self.directory, self.root)
        self.assertTrue(any(item.analyzer == "stale-reference" for item in after))

    def test_created_percent_encoded_reference_invalidates_missing_result(self) -> None:
        capture = replace(
            self.capture,
            segments=(
                Segment(
                    "link",
                    "instruction",
                    "Read [guide](guide%20notes.md#usage).",
                    "AGENTS.md",
                ),
            ),
        )
        before = cache.analyze_cached(capture, self.directory, self.root)
        self.assertTrue(any(item.analyzer == "stale-reference" for item in before))
        key = cache.cache_key(capture, self.root)
        (self.root / "guide notes.md").write_text("# Usage", encoding="utf-8")
        self.assertNotEqual(key, cache.cache_key(capture, self.root))
        after = cache.analyze_cached(capture, self.directory, self.root)
        self.assertFalse(any(item.analyzer == "stale-reference" for item in after))

    def test_corrupt_or_non_object_cache_recomputes(self) -> None:
        expected = self._populate()
        for text in ("not JSON", "[]", "null", '{"schema_version":NaN}', "{"):
            with self.subTest(text=text):
                self._entry().write_text(text, encoding="utf-8")
                self.assertEqual(
                    cache.analyze_cached(self.capture, self.directory, self.root),
                    expected,
                )

    def test_malformed_cached_findings_recompute(self) -> None:
        expected = self._populate()
        entry = self._entry()
        valid = json.loads(entry.read_text(encoding="utf-8"))
        changes: tuple[tuple[str, object], ...] = (
            ("analyzer", "invented"),
            ("id", ""),
            ("severity", "urgent"),
            ("confidence", "certain"),
            ("method", 7),
            ("sources", [3]),
            ("experimental", 1),
            ("evidence", []),
        )
        for field, value in changes:
            with self.subTest(field=field):
                damaged = json.loads(json.dumps(valid))
                damaged["findings"][0][field] = value
                entry.write_text(json.dumps(damaged), encoding="utf-8")
                self.assertEqual(
                    cache.analyze_cached(self.capture, self.directory, self.root),
                    expected,
                )

    def test_cached_evidence_must_match_exact_capture_passage(self) -> None:
        expected = self._populate()
        entry = self._entry()
        valid = json.loads(entry.read_text(encoding="utf-8"))
        changes: tuple[tuple[str, object], ...] = (
            ("source", "outside.md"),
            ("start_line", True),
            ("start_line", 0),
            ("end_line", -1),
            ("end_line", 1000),
            ("text", "Forged passage."),
        )
        for field, value in changes:
            with self.subTest(field=field):
                damaged = json.loads(json.dumps(valid))
                damaged["findings"][0]["evidence"][0][field] = value
                entry.write_text(json.dumps(damaged), encoding="utf-8")
                self.assertEqual(
                    cache.analyze_cached(self.capture, self.directory, self.root),
                    expected,
                )

    def test_duplicate_finding_ids_and_wrong_envelope_recompute(self) -> None:
        expected = self._populate()
        entry = self._entry()
        valid = json.loads(entry.read_text(encoding="utf-8"))
        invalid_records = (
            {**valid, "schema_version": True},
            {**valid, "key": "wrong"},
            {**valid, "unknown": "field"},
            {**valid, "findings": valid["findings"] + valid["findings"]},
        )
        for invalid in invalid_records:
            with self.subTest(invalid=invalid):
                entry.write_text(json.dumps(invalid), encoding="utf-8")
                self.assertEqual(
                    cache.analyze_cached(self.capture, self.directory, self.root),
                    expected,
                )

    def test_cache_does_not_persist_unrelated_capture_text(self) -> None:
        unique = "UNIQUE-PRIVATE-UNRELATED-CAPTURE-TEXT-0123456789"
        capture = replace(
            self.capture,
            segments=self.capture.segments + (Segment("private", "user", unique, "#/messages/9"),),
        )
        cache.analyze_cached(capture, self.directory, self.root)
        contents = "".join(
            path.read_text(encoding="utf-8") for path in self.directory.glob("*.json")
        )
        self.assertNotIn(unique, contents)
        self.assertFalse(tuple(self.directory.glob("*.tmp")))

    def test_unwritable_cache_does_not_prevent_analysis(self) -> None:
        self.directory.write_text("This path is a file.", encoding="utf-8")
        result = cache.analyze_cached(self.capture, self.directory, self.root)
        self.assertTrue(any(item.analyzer == "duplicate" for item in result))


if __name__ == "__main__":
    unittest.main()
