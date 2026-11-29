"""Scoring must not reward a wrong pair or turn absent evidence into success."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast
from unittest.mock import patch

from context_xray import evaluation
from context_xray.models import Evidence, Finding

ROOT = Path(__file__).resolve().parents[1]


def artifact(score: float = 1.0, scope: str = "format") -> dict[str, Any]:
    return {
        "schema_version": 1,
        "evaluator": {"id": "local-reference-check", "version": "1"},
        "generation": {"model": "declared-test-model", "settings": {"temperature": 0}},
        "metrics": {
            "check": {
                "method": "reference-match", "version": "1",
                "scope": scope, "higher_is_better": True,
            }
        },
        "results": [{"prompt_id": "p1", "prompt": "Return a JSON answer.",
                     "output": '{"answer":42}', "metrics": {"check": score}}],
    }


class EvaluationTests(unittest.TestCase):
    def dataset(self) -> dict[str, Any]:
        data: dict[str, Any] = json.loads((ROOT / "benchmarks/cases.json").read_text(encoding="utf-8"))
        data["cases"] = [data["cases"][0]]
        return data

    def run_dataset(self, data: dict[str, Any]) -> dict[str, Any]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return cast(dict[str, Any], evaluation.evaluate(path))

    def prediction(self, end: int = 3, ident: str = "predicted") -> Finding:
        text = "Preserve each diagnostic record until the release review is complete."
        return Finding(ident, "duplicate", "info", "high", "exact_bytes", "Duplicate",
                       (Evidence("AGENTS.md", 1, 1, text),
                        Evidence("AGENTS.md", end, end, "" if end == 2 else text)), (), True)

    def test_repeated_correct_prediction_earns_one_tp_and_one_fp(self) -> None:
        with patch("context_xray.evaluation.analyzers.analyze", return_value=(
            self.prediction(), self.prediction(ident="another"),
        )):
            result = self.run_dataset(self.dataset())
        metrics = result["by_split"]["heldout"]["analyzers"]["duplicate"]
        self.assertEqual((metrics["tp"], metrics["fp"], metrics["fn"]), (1, 1, 0))
        self.assertEqual(metrics["precision"], 0.5)

    def test_wrong_pair_is_fp_and_fn_not_a_true_positive(self) -> None:
        with patch("context_xray.evaluation.analyzers.analyze",
                   return_value=(self.prediction(end=2),)):
            result = self.run_dataset(self.dataset())
        metrics = result["by_split"]["heldout"]["analyzers"]["duplicate"]
        self.assertEqual((metrics["tp"], metrics["fp"], metrics["fn"]), (0, 1, 1))

    def test_no_predictions_retains_positive_as_fn_and_precision_undefined(self) -> None:
        with patch("context_xray.evaluation.analyzers.analyze", return_value=()):
            result = self.run_dataset(self.dataset())
        metrics = result["by_split"]["heldout"]["analyzers"]["duplicate"]
        self.assertIsNone(metrics["precision"])
        self.assertEqual(metrics["recall"], 0.0)
        self.assertEqual(metrics["no_finding_positive_cases"], 1)

    def test_invalid_corpus_does_not_become_a_clean_negative(self) -> None:
        variants: list[dict[str, Any]] = []
        data = self.dataset()
        data["cases"].append(copy.deepcopy(data["cases"][0]))
        variants.append(data)
        for field, value in (("start_line", True), ("end_line", 99),
                             ("start_line", 0), ("end_line", 0)):
            data = self.dataset()
            data["cases"][0]["expected"][0]["evidence"][0][field] = value
            variants.append(data)
        for label_field, label_value in (("analyzer", "imaginary"), ("evidence", [])):
            data = self.dataset()
            data["cases"][0]["expected"][0][label_field] = label_value
            variants.append(data)
        for bad_limit in (True, -1, float("nan"), float("inf")):
            data = self.dataset()
            data["cases"][0]["config"]["tool_output_limit"] = bad_limit
            variants.append(data)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.run_dataset(data)

    def test_case_hash_detects_label_and_threshold_tampering(self) -> None:
        data = self.dataset()
        data["cases"][0]["config"]["tool_output_limit"] = 99
        with self.assertRaisesRegex(ValueError, "hash|fingerprint"):
            self.run_dataset(data)

    def test_malformed_adjudication_and_singleton_duplicate_label_are_rejected(self) -> None:
        data = self.dataset()
        data["freeze"]["adjudications"] = [1]
        with self.assertRaises(ValueError):
            self.run_dataset(data)
        data = self.dataset()
        case = data["cases"][0]
        case["expected"][0]["evidence"].pop()
        case["sha256"] = hashlib.sha256(json.dumps(
            {key: value for key, value in case.items() if key != "sha256"},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode()).hexdigest()
        with self.assertRaises(ValueError):
            self.run_dataset(data)

    def test_unsafe_fixture_paths_are_validation_errors(self) -> None:
        for files in ({"../outside.md": "x"}, {"NUL.txt": "x"},
                      {"bad?.md": "x"}, {"docs": "x", "docs/a.md": "y"}):
            data = self.dataset()
            case = data["cases"][0]
            case["files"] = files
            case["sha256"] = hashlib.sha256(json.dumps(
                {key: value for key, value in case.items() if key != "sha256"},
                sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            ).encode()).hexdigest()
            with self.subTest(files=files), self.assertRaises(ValueError):
                self.run_dataset(data)

    def test_all_negative_corpus_has_undefined_recall(self) -> None:
        data = json.loads((ROOT / "benchmarks/cases.json").read_text(encoding="utf-8"))
        data["cases"] = [case for case in data["cases"] if case["id"] == "H-O02"]
        result = self.run_dataset(data)
        metrics = result["by_split"]["heldout"]["analyzers"]["oversized-output"]
        self.assertIsNone(metrics["recall"])
        self.assertIsNone(metrics["precision"])
        self.assertEqual(metrics["negative_cases"], 1)

    def test_full_frozen_corpus_reports_six_categories_and_semantic_misses(self) -> None:
        result: Any = evaluation.evaluate(ROOT / "benchmarks/cases.json")
        metrics = result["by_split"]["heldout"]["analyzers"]
        self.assertEqual(len(metrics), 6)
        self.assertGreaterEqual(metrics["contradiction"]["semantic_challenge_fn"], 2)
        self.assertEqual(result["dataset"]["case_count"], 34)

    def test_benchmark_applies_only_fixture_copy_and_records_zero_case(self) -> None:
        fixture = ROOT / "benchmarks/fixtures/synthetic-projects.json"
        before = hashlib.sha256(fixture.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            result: Any = evaluation.benchmark(path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), result)
        rows = {row["id"]: row for row in result["projects"]}
        applied = rows["duplicate-and-advisories"]
        self.assertEqual(applied["applied_proposal_ids"], applied["selected_proposal_ids"])
        self.assertEqual(applied["applied_paths"], ["AGENTS.md"])
        self.assertGreater(rows["duplicate-and-advisories"]["applied_estimated_tokens_saved"], 0)
        self.assertEqual(rows["unchanged"]["applied_estimated_tokens_saved"], 0)
        self.assertEqual(rows["unchanged"]["applied_proposal_ids"], [])
        self.assertIsNone(result["provider_dollar_savings"])
        self.assertEqual(result["quality_status"], "not_measured")
        self.assertEqual(hashlib.sha256(fixture.read_bytes()).hexdigest(), before)

    def test_benchmark_library_rejects_non_json_output_before_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "AGENTS.md"
            original = b"Preserve the instructions without an explicit selection.\n"
            path.write_bytes(original)
            with self.assertRaises(ValueError):
                evaluation.benchmark(path)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual({item.name for item in path.parent.iterdir()}, {"AGENTS.md"})

    def test_benchmark_output_cannot_replace_a_consumed_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "benchmarks" / "fixtures" / "synthetic-projects.json"
            source.parent.mkdir(parents=True)
            original = (ROOT / "benchmarks" / "fixtures" / source.name).read_bytes()
            source.write_bytes(original)
            with patch.object(evaluation, "__file__", str(root / "src/context_xray/evaluation.py")):
                with self.assertRaises(ValueError):
                    evaluation.benchmark(source)
            self.assertEqual(source.read_bytes(), original)

    @unittest.skipUnless(os.name == "nt", "Windows junction boundary regression")
    def test_benchmark_library_preserves_output_beyond_a_junction(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "benchmark.json"
            original = b'{"sentinel":"preserve this external artifact"}'
            external.write_bytes(original)
            junction = root / "linked"
            linked = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(junction), outside],
                capture_output=True,
                check=False,
            )
            if linked.returncode:
                self.skipTest("Creating junctions is unavailable on this host")
            try:
                with self.assertRaises(ValueError):
                    evaluation.benchmark(junction / "benchmark.json")
                self.assertEqual(external.read_bytes(), original)
                self.assertEqual({item.name for item in external.parent.iterdir()}, {"benchmark.json"})
            finally:
                junction.rmdir()


class QualityTests(unittest.TestCase):
    def test_absent_baseline_never_passes(self) -> None:
        result = evaluation.compare_quality(None, artifact())
        self.assertEqual(result["status"], "unverified")
        self.assertIsNone(result["passed"])

    def test_format_pass_does_not_claim_overall_quality(self) -> None:
        result = evaluation.compare_quality(artifact(), artifact())
        self.assertTrue(result["passed"])
        self.assertEqual(result["overall_quality"], "not_measured")

    def test_regression_is_per_prompt_with_explicit_tolerance(self) -> None:
        before, after = artifact(), artifact(0.75)
        self.assertFalse(evaluation.compare_quality(before, after)["passed"])
        self.assertTrue(evaluation.compare_quality(before, after, 0.25)["passed"])
        before["results"].append({"prompt_id": "p2", "prompt": "Second", "output": "a",
                                  "metrics": {"check": 0}})
        after["results"].append({"prompt_id": "p2", "prompt": "Second", "output": "b",
                                 "metrics": {"check": 10}})
        self.assertFalse(evaluation.compare_quality(before, after)["passed"])

    def test_quality_strictly_validates_scores_tolerance_and_schema(self) -> None:
        for bad in (True, "1", None, float("nan"), float("inf")):
            candidate = artifact()
            candidate["results"][0]["metrics"]["check"] = bad
            with self.subTest(score=bad), self.assertRaises(ValueError):
                evaluation.compare_quality(artifact(), candidate)
        for bad_tolerance in (True, -0.01, float("nan"), float("inf")):
            with self.subTest(tolerance=bad_tolerance), self.assertRaises(ValueError):
                evaluation.compare_quality(artifact(), artifact(), bad_tolerance)
        mutations: tuple[Callable[[dict[str, Any]], object], ...] = (
            lambda data: data.update(schema_version=True),
            lambda data: data.update(extra="unexpected"),
            lambda data: data["results"].append(copy.deepcopy(data["results"][0])),
            lambda data: data["results"][0].update(prompt_id=""),
            lambda data: data["results"][0].update(metrics={}),
            lambda data: data["metrics"]["check"].update(higher_is_better=False),
            lambda data: data["metrics"]["check"].update(scope=[]),
        )
        for mutation in mutations:
            data = artifact()
            mutation(data)
            with self.subTest(data=data), self.assertRaises(ValueError):
                evaluation.compare_quality(artifact(), data)

    def test_large_integer_regression_is_not_hidden_by_float_rounding(self) -> None:
        before, after = artifact(), artifact()
        before["results"][0]["metrics"]["check"] = 2**53 + 1
        after["results"][0]["metrics"]["check"] = 2**53
        self.assertFalse(evaluation.compare_quality(before, after)["passed"])

    def test_quality_rejects_non_json_nested_settings(self) -> None:
        cyclic: list[object] = []
        cyclic.append(cyclic)
        for settings in ({1: "x"}, {"values": (1, 2)}, {"value": object()},
                         {"bad": "\ud800"}, {"cycle": cyclic}):
            data = artifact()
            data["generation"]["settings"] = settings
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                evaluation.compare_quality(data, data)

    def test_mismatched_evaluator_inputs_or_prompt_sets_fail_validation(self) -> None:
        mutations: tuple[Callable[[dict[str, Any]], object], ...] = (
            lambda data: data["evaluator"].update(version="2"),
            lambda data: data["generation"].update(model="different"),
            lambda data: data["generation"]["settings"].update(temperature=True),
            lambda data: data["metrics"]["check"].update(method="different"),
            lambda data: data["results"][0].update(prompt="Different prompt"),
            lambda data: data["results"][0].update(prompt_id="p2"),
        )
        for mutation in mutations:
            data = artifact()
            mutation(data)
            with self.subTest(data=data), self.assertRaises(ValueError):
                evaluation.compare_quality(artifact(), data)


if __name__ == "__main__":
    unittest.main()
