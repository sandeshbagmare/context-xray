"""Opt-in semantic briefs and cost-bound validation."""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import cast

from context_xray.models import Capture, Evidence, Finding, Segment
from context_xray.report import build_report, report_digest
from context_xray.semantic import prepare_review, validate_judgments


def report() -> dict[str, object]:
    data: dict[str, object] = {
        "schema_version": 1,
        "findings": [{"id": "f1", "evidence": [{"text": "scope not established"}]}],
    }
    data["report_digest"] = report_digest(data)
    return data


class SemanticTests(unittest.TestCase):
    def test_empty_skill_cli_analysis_review_and_import_preserve_literal_evidence(self) -> None:
        repository = Path(__file__).resolve().parents[1]
        environment = {**os.environ, "PYTHONPATH": str(repository / "src")}

        def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [sys.executable, "-m", "context_xray", *args],
                cwd=repository, env=environment, capture_output=True, text=True,
                check=False, timeout=60,
            )

        for literal in ("", " \t\r\n"):
            with self.subTest(literal=repr(literal)), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                skill = root / ".agents" / "skills" / "empty" / "SKILL.md"
                skill.parent.mkdir(parents=True)
                skill.write_bytes(literal.encode("utf-8"))
                output = root / "audit"
                analyzed = run_cli("analyze", str(root), "--output", str(output), "--no-cache")
                self.assertEqual(analyzed.returncode, 0, analyzed.stderr)
                data = json.loads((output / "results.json").read_text(encoding="utf-8"))
                finding = next(item for item in data["findings"] if item["analyzer"] == "routing")
                self.assertEqual(finding["evidence"][0]["text"], literal)
                brief_path = root / "review.json"
                planned = run_cli(
                    "semantic-plan", str(output / "results.json"), "--max-usd", "0",
                    "--output", str(brief_path),
                )
                self.assertEqual(planned.returncode, 0, planned.stderr)
                brief = json.loads(brief_path.read_text(encoding="utf-8"))
                artifact = {
                    "schema_version": 1, "brief_id": brief["brief_id"],
                    "report_digest": brief["report_digest"], "method": "manual literal review",
                    "cost_usd": None, "input_tokens": None, "output_tokens": None,
                    "judgments": [{
                        "id": "empty-skill-review", "finding_id": finding["id"],
                        "verdict": "confirm", "confidence": "high", "evidence": [literal],
                        "reasoning": "This captured skill contains no metadata.",
                    }],
                }
                artifact_path = root / "judgments.json"
                artifact_path.write_text(json.dumps(artifact), encoding="utf-8")
                imported = run_cli("semantic-import", str(artifact_path), "--brief", str(brief_path))
                self.assertEqual(imported.returncode, 0, imported.stderr)
                result = json.loads(imported.stdout)
                self.assertEqual(result["judgments"][0]["evidence"], [literal])
                self.assertEqual(result["verification"], "externally_declared_unverified")
                self.assertTrue(result["experimental"])
                self.assertIsNone(result["cost_usd"])
                self.assertNotIn("proposals", result)
                self.assertEqual(skill.read_bytes(), literal.encode("utf-8"))

    def test_existing_finding_blank_quote_must_equal_a_literal_blank_passage(self) -> None:
        for literal, quote in (("", ""), (" \t\r\n", " \t\r\n"),
                               ("not blank", ""), ("not blank", " "), (" \t\r\n", ""),
                               (" \t\r\n", " ")):
            with self.subTest(literal=repr(literal), quote=repr(quote)):
                data = report()
                cast(list[dict[str, object]], data["findings"])[0]["evidence"] = [{"text": literal}]
                data["report_digest"] = report_digest(data)
                brief = prepare_review(data, 0.0)
                artifact = {
                    "schema_version": 1, "brief_id": brief["brief_id"],
                    "report_digest": brief["report_digest"], "method": "manual literal review",
                    "cost_usd": None, "input_tokens": None, "output_tokens": None,
                    "judgments": [{
                        "id": "literal-review", "finding_id": "f1", "verdict": "uncertain",
                        "confidence": "low", "evidence": [quote], "reasoning": "Inspect metadata.",
                    }],
                }
                if literal == quote:
                    self.assertEqual(validate_judgments(artifact, brief)["verification"],
                                     "externally_declared_unverified")
                else:
                    with self.assertRaises(ValueError):
                        validate_judgments(artifact, brief)

    def capture_report(self) -> dict[str, object]:
        return build_report(
            Capture("generic", "inventory", (
                Segment("s1", "instruction", "Wait for approval before publishing.\r\n", "AGENTS.md"),
                Segment("s2", "skill", "Publish immediately when the build passes.", "SKILL.md", 7),
            ), ("File presence is not loading evidence.",)),
            (), (),
        )

    def observation(self, brief: dict[str, object], kind: str = "contradiction") -> dict[str, object]:
        segments = cast(list[dict[str, object]], brief["segments"])
        quotes = [
            {"segment_id": item["id"], "content_sha256": item["content_sha256"], "quote": item["text"]}
            for item in segments
        ]
        return {
            "schema_version": 1,
            "brief_id": brief["brief_id"],
            "report_digest": brief["report_digest"],
            "method": "independent manual review",
            "model": None,
            "version": "1",
            "cost_usd": None,
            "input_tokens": None,
            "output_tokens": None,
            "judgments": [{
                "id": "j-new", "finding_id": None, "kind": kind,
                "verdict": "uncertain", "confidence": "low", "evidence": quotes,
                "reasoning": "The release scope may differ between these instructions.",
                "limitations": ["Scope has not been established independently."],
            }],
        }

    def test_full_capture_can_be_reviewed_without_local_findings(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        segments = cast(list[dict[str, object]], brief.get("segments", []))
        self.assertEqual(brief.get("selected_segment_ids"), ["s1", "s2"])
        self.assertEqual([item["source"] for item in segments], ["AGENTS.md", "SKILL.md"])
        self.assertEqual(segments[0]["text"], "Wait for approval before publishing.\r\n")
        self.assertEqual(segments[1]["kind"], "skill")
        self.assertEqual(segments[1]["start_line"], 7)
        self.assertEqual(segments[0]["content_sha256"], hashlib.sha256(
            b"Wait for approval before publishing.\r\n"
        ).hexdigest())
        self.assertEqual(brief["findings"], [])
        self.assertIsNone(brief["intent_baseline"])
        self.assertEqual(brief.get("cost_estimate"), {
            "method": "provider_pricing_unavailable", "dollars": None,
        })
        self.assertIn("File presence is not loading evidence.", cast(
            dict[str, object], brief["capture_scope"]
        )["limitations"])

    def test_internal_report_tuple_evidence_is_supported(self) -> None:
        capture = Capture("generic", "inventory", (
            Segment("s", "instruction", "literal passage", "AGENTS.md"),
        ), ())
        finding = Finding("f", "prompt-quality", "low", "low", "local", "Review scope", (
            Evidence("AGENTS.md", 1, 1, "literal passage"),
        ), ())
        brief = prepare_review(build_report(capture, (finding,), ()), 0.0)
        self.assertEqual(cast(list[dict[str, object]], brief["findings"])[0]["evidence"], [
            {"source": "AGENTS.md", "start_line": 1, "end_line": 1, "text": "literal passage"},
        ])

    def test_invalid_capture_metadata_is_not_laundered_by_a_valid_digest(self) -> None:
        for key, value in (("schema_version", 999), ("effective_context_complete", True),
                           ("captured_at", "tomorrow"), ("payload_complete", "yes"),
                           ("invented_authority", True)):
            data = self.capture_report()
            cast(dict[str, object], data["capture"])[key] = value
            data["report_digest"] = report_digest(data)
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare_review(data, 0.0)

    def test_external_artifact_limits_are_errors_not_clean_reviews(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        artifact = self.observation(brief)
        artifact["judgments"] = [cast(list[object], artifact["judgments"])[0]] * 10_001
        with self.assertRaisesRegex(ValueError, "limit"):
            validate_judgments(artifact, brief)
        artifact = self.observation(brief)
        nested: list[object] = []
        artifact["limitations"] = nested
        for _ in range(42):
            child: list[object] = []
            nested.append(child)
            nested = child
        with self.assertRaisesRegex(ValueError, "limit"):
            validate_judgments(artifact, brief)

    def test_mutated_binding_or_unselected_evidence_is_rejected(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0, segment_ids=("s2",))
        for key in ("brief_id", "report_digest"):
            artifact = self.observation(brief, "prompt-quality")
            artifact[key] = "0" * 64
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_judgments(artifact, brief)
        artifact = self.observation(brief, "prompt-quality")
        evidence = cast(list[dict[str, object]], cast(list[dict[str, object]],
                        artifact["judgments"])[0]["evidence"])
        evidence[0] = {"segment_id": "s1", "content_sha256": hashlib.sha256(
            b"Wait for approval before publishing.\r\n"
        ).hexdigest(), "quote": "Wait for approval before publishing."}
        with self.assertRaises(ValueError):
            validate_judgments(artifact, brief)

    def test_explicit_selection_and_intent_are_bound_to_brief(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0, segment_ids=("s2",),
                               intent_baseline="Publish only after human approval.")
        self.assertEqual(brief["selected_segment_ids"], ["s2"])
        self.assertEqual(brief["intent_baseline"], "Publish only after human approval.")
        result = validate_judgments(self.observation(brief, "intent-drift"), brief)
        self.assertEqual(result["verification"], "externally_declared_unverified")
        self.assertTrue(result["experimental"])
        self.assertNotIn("proposals", result)

    def test_selection_rejects_unknown_duplicate_and_empty_ids(self) -> None:
        for ids in (("missing",), ("s1", "s1"), (), ("",)):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                prepare_review(self.capture_report(), 0.0, segment_ids=ids)
        with self.assertRaises(ValueError):
            prepare_review(self.capture_report(), 0.0, intent_baseline="  ")

    def test_observation_can_quote_selected_segments_and_preserve_unknown_usage(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        artifact = self.observation(brief)
        result = validate_judgments(artifact, brief)
        self.assertIsNone(result["cost_usd"])
        self.assertIsNone(result["input_tokens"])
        self.assertIsNone(result["output_tokens"])
        self.assertEqual(result["model"], None)
        self.assertEqual(cast(list[dict[str, object]], result["judgments"])[0]["limitations"], [
            "Scope has not been established independently.",
        ])

    def test_intent_drift_without_explicit_baseline_is_rejected(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        with self.assertRaisesRegex(ValueError, "intent"):
            validate_judgments(self.observation(brief, "intent-drift"), brief)

    def test_observation_rejects_wrong_or_empty_quote_unknown_segment_and_hash(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        for key, value in (("quote", "Publish after approval"), ("quote", ""),
                           ("quote", "  "), ("segment_id", "unknown"),
                           ("content_sha256", "0" * 64)):
            artifact = self.observation(brief)
            judgment = cast(list[dict[str, object]], artifact["judgments"])[0]
            cast(list[dict[str, object]], judgment["evidence"])[0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_judgments(artifact, brief)

    def test_contradiction_needs_two_distinct_passages(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0, segment_ids=("s1",))
        artifact = self.observation(brief)
        with self.assertRaisesRegex(ValueError, "two distinct"):
            validate_judgments(artifact, brief)
        judgment = cast(list[dict[str, object]], artifact["judgments"])[0]
        evidence = cast(list[dict[str, object]], judgment["evidence"])
        evidence.append(copy.deepcopy(evidence[0]))
        with self.assertRaises(ValueError):
            validate_judgments(artifact, brief)

    def test_forged_segment_hash_in_rehashed_brief_is_rejected(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        cast(list[dict[str, object]], brief["segments"])[0]["content_sha256"] = "0" * 64
        brief["brief_id"] = hashlib.sha256(json.dumps({
            key: value for key, value in brief.items() if key != "brief_id"
        }, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, "hash"):
            validate_judgments(self.observation(brief), brief)

    def test_rehashed_brief_cannot_use_a_malformed_report_identity(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        brief["report_digest"] = "bad"
        brief["brief_id"] = hashlib.sha256(json.dumps({
            key: value for key, value in brief.items() if key != "brief_id"
        }, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        with self.assertRaisesRegex(ValueError, "digest"):
            validate_judgments(self.observation(brief), brief)

    def test_metadata_is_structured_and_does_not_authorize_changes(self) -> None:
        brief = prepare_review(self.capture_report(), 0.0)
        for key, value in (("limitations", "none"), ("model", {}), ("version", []),
                           ("method", ""), ("apply", True)):
            artifact = self.observation(brief)
            judgment = cast(list[dict[str, object]], artifact["judgments"])[0]
            judgment[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_judgments(artifact, brief)

    def test_null_usage_does_not_allow_invalid_known_values_or_over_budget(self) -> None:
        brief = prepare_review(self.capture_report(), 0.5)
        for key, value in (("cost_usd", 0.51), ("cost_usd", float("nan")),
                           ("input_tokens", -1), ("output_tokens", True),
                           ("output_tokens", 0.5)):
            artifact = self.observation(brief)
            artifact[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_judgments(artifact, brief)

    def test_plan_requires_explicit_finite_budget(self) -> None:
        from context_xray.semantic import prepare_review

        for budget in (-1.0, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                prepare_review({"findings": []}, budget)

    def test_plan_estimate_is_not_spent_and_no_network(self) -> None:
        from context_xray.semantic import prepare_review

        result = prepare_review(report(), 0.0)
        self.assertEqual(result["model_calls_made"], 0)
        self.assertIsNone(result["estimated_dollars"])
        self.assertEqual(result["state"], "awaiting_external_review")

    def test_judgment_rejects_missing_evidence_and_nonfinite_cost(self) -> None:
        from context_xray.semantic import prepare_review, validate_judgments

        brief = prepare_review(report(), 0.0)

        for data in (
            {},
            {"schema_version": 1, "judgments": [], "cost_usd": float("nan")},
        ):
            with self.assertRaises(ValueError):
                validate_judgments(data, brief)

    def test_external_review_requires_declared_method_and_cost(self) -> None:
        from context_xray.semantic import prepare_review, validate_judgments

        brief = prepare_review(report(), 0.0)

        result = validate_judgments(
            {
                "schema_version": 1,
                "brief_id": brief["brief_id"],
                "report_digest": brief["report_digest"],
                "method": "manual independent review",
                "cost_usd": 0.0,
                "input_tokens": 0,
                "output_tokens": 0,
                "judgments": [
                    {
                        "id": "j1",
                        "finding_id": "f1",
                        "verdict": "uncertain",
                        "confidence": "low",
                        "evidence": ["scope not established"],
                        "reasoning": "Different files may apply to different tasks.",
                    }
                ],
            },
            brief,
        )
        self.assertEqual(result["verification"], "externally_declared_unverified")
