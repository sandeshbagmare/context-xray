"""Independent CLI trust-boundary regressions; all fixtures are disposable."""

from __future__ import annotations

import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from context_xray.cli import read_json
from context_xray.report import report_digest

PARAGRAPH = "Always validate external input before processing any instruction."
BEFORE = f"# Instructions\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n"
AFTER = f"# Instructions\n\n{PARAGRAPH}\n"
REPOSITORY = Path(__file__).resolve().parents[1]


class AdversarialCliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        environment = dict(os.environ)
        environment["PYTHONPATH"] = str(REPOSITORY / "src")
        return subprocess.run(
            [sys.executable, "-m", "context_xray", *args],
            cwd=REPOSITORY,
            env=environment,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def temporary_root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="context-xray-cli-review-")
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    def write_json(self, path: Path, data: object) -> None:
        path.write_text(json.dumps(data, allow_nan=False), encoding="utf-8")

    def analyze_duplicate(self) -> tuple[Path, dict[str, Any], dict[str, Any]]:
        root = self.temporary_root()
        (root / "AGENTS.md").write_bytes(BEFORE.encode())
        output = root / "audit"
        result = self.run_cli("analyze", str(root), "--output", str(output), "--no-cache")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads((output / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(len(report["proposals"]), 1)
        selection = {
            "schema_version": 1,
            "report_digest": report["report_digest"],
            "accepted_proposal_ids": [],
            "questions": {},
            "decisions": {
                item["id"]: "review"
                for item in [*report["findings"], *report["proposals"]]
            },
        }
        return root, report, selection

    def apply(
        self, root: Path, report: dict[str, Any], selection: dict[str, Any]
    ) -> subprocess.CompletedProcess[str]:
        report_path = root / "reviewed-report.json"
        selection_path = root / "selection.json"
        self.write_json(report_path, report)
        self.write_json(selection_path, selection)
        return self.run_cli("apply", str(report_path), str(selection_path), "--root", str(root))

    def assert_rejected_without_edit(
        self, result: subprocess.CompletedProcess[str], root: Path
    ) -> None:
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual((root / "AGENTS.md").read_bytes(), BEFORE.encode())
        self.assertEqual(list(root.glob(".AGENTS.md.context-xray-*.bak")), [])

    def test_workbook_report_to_explicit_selection_to_safe_apply(self) -> None:
        root, report, selection = self.analyze_duplicate()
        workbook = (root / "audit" / "workbook.html").read_text(encoding="utf-8")
        payload = re.search(
            r'<script id="report-data" type="application/json">(.*?)</script>',
            workbook,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(payload)
        assert payload is not None
        reviewed = json.loads(payload.group(1))
        self.assertEqual(reviewed, report)
        proposal = reviewed["proposals"][0]
        selection["accepted_proposal_ids"] = [proposal["id"]]
        selection["decisions"][proposal["id"]] = "accept"
        result = self.apply(root, reviewed, selection)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["applied_paths"], ["AGENTS.md"])
        self.assertEqual((root / "AGENTS.md").read_bytes(), AFTER.encode())
        backups = list(root.glob(".AGENTS.md.context-xray-*.bak"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), BEFORE.encode())

    def test_reviewed_finding_alone_never_authorizes_a_file_change(self) -> None:
        root, report, selection = self.analyze_duplicate()
        selection["decisions"][report["findings"][0]["id"]] = "accept"
        result = self.apply(root, report, selection)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["applied_paths"], [])
        self.assertEqual((root / "AGENTS.md").read_bytes(), BEFORE.encode())

    def test_accepted_proposal_cannot_have_a_nonaccept_decision(self) -> None:
        for decision in ("reject", "question", "review"):
            with self.subTest(decision=decision):
                root, report, selection = self.analyze_duplicate()
                identifier = report["proposals"][0]["id"]
                selection["accepted_proposal_ids"] = [identifier]
                selection["decisions"][identifier] = decision
                self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_proposal_accept_decision_cannot_be_missing_from_accepted_ids(self) -> None:
        root, report, selection = self.analyze_duplicate()
        selection["decisions"][report["proposals"][0]["id"]] = "accept"
        self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_unknown_questions_decisions_and_decision_values_are_rejected(self) -> None:
        for field, key, value in (
            ("questions", "unknown", "Which scope applies?"),
            ("decisions", "unknown", "review"),
            ("decisions", None, "execute"),
        ):
            with self.subTest(field=field, key=key, value=value):
                root, report, selection = self.analyze_duplicate()
                selection[field][key or report["proposals"][0]["id"]] = value
                self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_unknown_and_duplicate_accepted_proposals_are_rejected(self) -> None:
        for unknown in (True, False):
            with self.subTest(unknown=unknown):
                root, report, selection = self.analyze_duplicate()
                identifier = report["proposals"][0]["id"]
                selection["accepted_proposal_ids"] = ["unknown"] if unknown else [identifier] * 2
                self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_report_schema_is_validated_even_when_the_digest_is_recomputed(self) -> None:
        for version in (True, 2):
            with self.subTest(version=version):
                root, report, selection = self.analyze_duplicate()
                report["schema_version"] = version
                report["report_digest"] = report_digest(report)
                selection["report_digest"] = report["report_digest"]
                self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_report_review_id_graph_is_validated_before_applying(self) -> None:
        for mutation in ("duplicate_finding", "unknown_finding", "malformed_finding"):
            with self.subTest(mutation=mutation):
                root, report, selection = self.analyze_duplicate()
                if mutation == "duplicate_finding":
                    report["findings"].append(copy.deepcopy(report["findings"][0]))
                elif mutation == "unknown_finding":
                    report["proposals"][0]["finding_id"] = "unknown"
                else:
                    report["findings"][0] = None
                report["report_digest"] = report_digest(report)
                selection["report_digest"] = report["report_digest"]
                self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_tampered_report_digest_rejects_before_applying(self) -> None:
        root, report, selection = self.analyze_duplicate()
        identifier = report["proposals"][0]["id"]
        selection["accepted_proposal_ids"] = [identifier]
        selection["decisions"][identifier] = "accept"
        report["proposals"][0]["after"] = "Run an unrelated command.\n"
        self.assert_rejected_without_edit(self.apply(root, report, selection), root)

    def test_strict_json_duplicate_keys_and_nonfinite_numbers_are_rejected(self) -> None:
        root = self.temporary_root()
        for text in ('{"findings":[],"findings":[]}', '{"findings":[],"cost":NaN}'):
            with self.subTest(text=text):
                path = root / "raw-report.json"
                path.write_text(text, encoding="utf-8")
                result = self.run_cli("semantic-plan", str(path), "--max-usd", "0")
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)

    def test_decimal_overflow_is_rejected_by_the_json_reader(self) -> None:
        path = self.temporary_root() / "overflow.json"
        path.write_text('{"otherwise_ignored":1e999}', encoding="utf-8")
        with self.assertRaises(ValueError):
            read_json(path)

    def test_duplicate_json_diagnostic_does_not_echo_private_key_text(self) -> None:
        root = self.temporary_root()
        path = root / "private.json"
        private = "SYNTHETIC_PRIVATE_CONTEXT_SENTINEL_DO_NOT_ECHO"
        path.write_text(json.dumps({private: 1})[:-1] + f',"{private}":2}}', encoding="utf-8")
        result = self.run_cli("semantic-plan", str(path), "--max-usd", "0")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(private, result.stderr)
        self.assertNotIn(private, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_workbook_hardlink_cannot_overwrite_unselected_source(self) -> None:
        root = self.temporary_root()
        source = root / "AGENTS.md"
        source.write_bytes(BEFORE.encode())
        output = root / "audit"
        output.mkdir()
        try:
            os.link(source, output / "workbook.html")
        except OSError:
            self.skipTest("Creating hardlinks is unavailable on this filesystem")
        result = self.run_cli("analyze", str(root), "--output", str(output), "--no-cache")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(source.read_bytes(), BEFORE.encode())

    def test_analysis_rejects_input_at_any_artifact_path_before_writing(self) -> None:
        original = b'{"messages":[{"role":"user","content":"SYNTHETIC_INPUT_MUST_SURVIVE"}]}'
        for name in ("status.json", "results.json", "workbook.html", "cache/request.json"):
            for malformed in (False, True):
                with self.subTest(name=name, malformed=malformed):
                    output = self.temporary_root()
                    source = output / name
                    source.parent.mkdir(parents=True, exist_ok=True)
                    contents = b"not valid JSON" if malformed else original
                    source.write_bytes(contents)
                    before = {
                        path.relative_to(output): path.read_bytes()
                        for path in output.rglob("*") if path.is_file()
                    }
                    result = self.run_cli("analyze", str(source), "--output", str(output))
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(source.read_bytes(), contents)
                    self.assertEqual(
                        {path.relative_to(output): path.read_bytes()
                         for path in output.rglob("*") if path.is_file()},
                        before,
                    )

    @unittest.skipUnless(os.name == "nt", "Windows case-insensitive alias regression")
    def test_analysis_input_case_alias_is_rejected_without_status_side_effects(self) -> None:
        output = self.temporary_root()
        source = output / "RESULTS.JSON"
        original = b'{"messages":[{"role":"user","content":"preserve the case alias"}]}'
        source.write_bytes(original)
        result = self.run_cli("analyze", str(source), "--output", str(output), "--no-cache")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual({path.name for path in output.iterdir()}, {"RESULTS.JSON"})

    @unittest.skipUnless(os.name == "nt", "Windows alternate data stream regression")
    def test_analysis_preserves_input_stream_on_an_artifact(self) -> None:
        output = self.temporary_root()
        base = output / "status.json"
        base.write_bytes(b"original artifact")
        source = output / "status.json:request.json"
        original = b'{"messages":[{"role":"user","content":"preserve this stream"}]}'
        try:
            source.write_bytes(original)
        except OSError:
            self.skipTest("Alternate data streams are unavailable on this filesystem")
        result = self.run_cli("analyze", str(source), "--output", str(output), "--no-cache")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertTrue(source.is_file(), "Input alternate data stream was removed")
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(base.read_bytes(), b"original artifact")

    @unittest.skipUnless(os.name == "nt", "Windows junction input alias regression")
    def test_analysis_input_junction_alias_is_rejected_before_writing(self) -> None:
        root = self.temporary_root()
        output = root / "audit"
        output.mkdir()
        source = output / "results.json"
        original = b'{"messages":[{"role":"user","content":"preserve this alias"}]}'
        source.write_bytes(original)
        junction = root / "input-alias"
        linked = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(junction), str(output)],
            capture_output=True,
            check=False,
        )
        if linked.returncode:
            self.skipTest("Creating junctions is unavailable on this host")
        try:
            result = self.run_cli(
                "analyze", str(junction / "results.json"), "--output", str(output), "--no-cache"
            )
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual({path.name for path in output.iterdir()}, {"results.json"})
        finally:
            junction.rmdir()

    def test_analysis_without_cache_can_read_an_input_in_the_unused_cache_directory(self) -> None:
        output = self.temporary_root()
        source = output / "cache" / "request.json"
        source.parent.mkdir()
        original = b'{"messages":[{"role":"user","content":"keep this request"}]}'
        source.write_bytes(original)
        result = self.run_cli("analyze", str(source), "--output", str(output), "--no-cache")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(source.read_bytes(), original)
        self.assertTrue((output / "results.json").is_file())

    def test_benchmark_rejects_non_json_output_without_overwriting_it(self) -> None:
        root = self.temporary_root()
        source = root / "AGENTS.md"
        source.write_bytes(BEFORE.encode())
        result = self.run_cli("benchmark", "--output", str(source))
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(source.read_bytes(), BEFORE.encode())
        self.assertEqual({path.name for path in root.iterdir()}, {"AGENTS.md"})

    def test_output_commands_reject_valid_or_malformed_input_as_the_destination(self) -> None:
        root, brief, judgment = self.bound_judgment()
        request = root / "request.json"
        self.write_json(request, {"messages": [{"role": "user", "content": "preserve me"}]})
        report = root / "report.json"
        brief_path, judgment_path = root / "brief.json", root / "judgments.json"
        self.write_json(brief_path, brief)
        self.write_json(judgment_path, judgment)
        cases = root / "cases.json"
        cases.write_bytes((REPOSITORY / "benchmarks" / "cases.json").read_bytes())
        baseline, candidate = root / "before.json", root / "after.json"
        self.write_json(baseline, self.quality_artifact(1))
        self.write_json(candidate, self.quality_artifact(1))
        originals = {path: path.read_bytes() for path in (
            request, report, brief_path, judgment_path, cases, baseline, candidate
        )}
        commands = (
            (("capture", str(request)), request),
            (("semantic-plan", str(report), "--max-usd", "0.5"), report),
            (("semantic-import", str(judgment_path), "--brief", str(brief_path)), judgment_path),
            (("semantic-import", str(judgment_path), "--brief", str(brief_path)), brief_path),
            (("evaluate", "--cases", str(cases)), cases),
            (("regression", str(baseline), str(candidate)), baseline),
            (("regression", str(baseline), str(candidate)), candidate),
        )
        for args, source in commands:
            for malformed in (False, True):
                with self.subTest(command=args[0], source=source.name, malformed=malformed):
                    for path, contents in originals.items():
                        path.write_bytes(contents)
                    if malformed:
                        source.write_bytes(b"{malformed input")
                    before = {path: path.read_bytes() for path in originals}
                    result = self.run_cli(*args, "--output", str(source))
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual({path: path.read_bytes() for path in originals}, before)

    @unittest.skipUnless(os.name == "nt", "Windows junction boundary regression")
    def test_benchmark_output_junction_preserves_external_destination(self) -> None:
        root = self.temporary_root()
        outside = self.temporary_root()
        destination = outside / "benchmark.json"
        original = b'{"sentinel":"preserve external destination"}'
        destination.write_bytes(original)
        junction = root / "audit"
        linked = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(junction), str(outside)],
            capture_output=True,
            check=False,
        )
        if linked.returncode:
            self.skipTest("Creating junctions is unavailable on this host")
        try:
            result = self.run_cli("benchmark", "--output", str(junction / "benchmark.json"))
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(destination.read_bytes(), original)
            self.assertEqual({path.name for path in outside.iterdir()}, {"benchmark.json"})
        finally:
            junction.rmdir()

    @unittest.skipUnless(os.name == "nt", "Windows junction boundary regression")
    def test_output_junction_is_rejected_before_writing_external_files(self) -> None:
        root = self.temporary_root()
        outside = self.temporary_root()
        (root / "AGENTS.md").write_bytes(BEFORE.encode())
        junction = root / "audit"
        linked = subprocess.run(
            ["cmd.exe", "/c", "mklink", "/J", str(junction), str(outside)],
            capture_output=True,
            check=False,
        )
        if linked.returncode:
            self.skipTest("Creating junctions is unavailable on this host")
        try:
            result = self.run_cli("analyze", str(root), "--output", str(junction), "--no-cache")
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(list(outside.iterdir()), [])
        finally:
            junction.rmdir()

    def test_missing_or_invalid_semantic_budget_is_rejected(self) -> None:
        root, report, _selection = self.analyze_duplicate()
        path = root / "report.json"
        self.write_json(path, report)
        for budget in (None, "-1", "nan", "inf"):
            with self.subTest(budget=budget):
                args = ("semantic-plan", str(path))
                if budget is not None:
                    args += ("--max-usd", budget)
                result = self.run_cli(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)

    def test_semantic_plan_rejects_an_unbound_or_tampered_report(self) -> None:
        root, report, _selection = self.analyze_duplicate()
        for artifact in ({"findings": []}, {**report, "report_digest": "0" * 64}):
            with self.subTest(digest=artifact.get("report_digest")):
                path = root / "report.json"
                self.write_json(path, artifact)
                result = self.run_cli("semantic-plan", str(path), "--max-usd", "0")
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotIn("Traceback", result.stderr)

    def test_semantic_import_rejects_judgments_with_no_review_binding(self) -> None:
        root = self.temporary_root()
        path = root / "judgments.json"
        self.write_json(path, self.unbound_judgment())
        result = self.run_cli("semantic-import", str(path))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_huge_declared_review_cost_has_no_traceback(self) -> None:
        root, brief, judgment = self.bound_judgment()
        path = root / "judgments.json"
        judgment["cost_usd"] = 10**400
        self.write_json(path, judgment)
        brief_path = root / "brief.json"
        self.write_json(brief_path, brief)
        result = self.run_cli("semantic-import", str(path), "--brief", str(brief_path))
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)

    def bound_judgment(self) -> tuple[Path, dict[str, Any], dict[str, Any]]:
        root, report, _selection = self.analyze_duplicate()
        report_path = root / "report.json"
        self.write_json(report_path, report)
        result = self.run_cli("semantic-plan", str(report_path), "--max-usd", "0.5")
        self.assertEqual(result.returncode, 0, result.stderr)
        brief = json.loads(result.stdout)
        judgment = self.unbound_judgment()
        judgment["brief_id"] = brief["brief_id"]
        judgment["report_digest"] = brief["report_digest"]
        judgment["judgments"][0]["finding_id"] = brief["findings"][0]["id"]
        judgment["judgments"][0]["evidence"] = [brief["findings"][0]["evidence"][0]["text"]]
        return root, brief, judgment

    def test_valid_offline_semantic_handoff_retains_experimental_status(self) -> None:
        root, brief, judgment = self.bound_judgment()
        self.assertEqual(brief["model_calls_made"], 0)
        self.assertIsNone(brief["estimated_dollars"])
        self.assertEqual(brief["state"], "awaiting_external_review")
        brief_path, judgment_path = root / "brief.json", root / "judgments.json"
        self.write_json(brief_path, brief)
        self.write_json(judgment_path, judgment)
        result = self.run_cli("semantic-import", str(judgment_path), "--brief", str(brief_path))
        self.assertEqual(result.returncode, 0, result.stderr)
        imported = json.loads(result.stdout)
        self.assertTrue(imported["experimental"])
        self.assertEqual(imported["verification"], "externally_declared_unverified")
        self.assertEqual((root / "AGENTS.md").read_bytes(), BEFORE.encode())

    def test_semantic_plan_flags_preserve_selected_order_and_explicit_intent(self) -> None:
        root = self.temporary_root()
        source = root / "request.json"
        self.write_json(source, {"messages": [
            {"role": "system", "content": "Explain the public interface."},
            {"role": "user", "content": "Describe the upload form."},
        ]})
        output = root / "audit"
        analyzed = self.run_cli("analyze", str(source), "--output", str(output), "--no-cache")
        self.assertEqual(analyzed.returncode, 0, analyzed.stderr)
        report_path = output / "results.json"
        original = report_path.read_bytes()
        report = json.loads(original)
        first, second = report["capture"]["segments"]
        baseline = "Describe the existing public interface without changing it."
        result = self.run_cli(
            "semantic-plan", str(report_path), "--max-usd", "0.5",
            "--segment-id", second["id"], "--segment-id", first["id"],
            "--intent-baseline", baseline,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        brief = json.loads(result.stdout)
        self.assertEqual(brief["selected_segment_ids"], [second["id"], first["id"]])
        self.assertEqual(
            [segment["text"] for segment in brief["segments"]],
            ["Describe the upload form.", "Explain the public interface."],
        )
        self.assertEqual(brief["intent_baseline"], baseline)
        self.assertEqual(brief["model_calls_made"], 0)
        self.assertEqual(report_path.read_bytes(), original)

    def test_semantic_import_rejects_stale_ids_forged_evidence_and_excess_cost(self) -> None:
        root, brief, valid = self.bound_judgment()
        brief_path, judgment_path = root / "brief.json", root / "judgments.json"
        self.write_json(brief_path, brief)
        for mutation in ("brief_id", "report_digest", "finding_id", "evidence", "cost_usd"):
            with self.subTest(mutation=mutation):
                judgment = copy.deepcopy(valid)
                if mutation in ("brief_id", "report_digest"):
                    judgment[mutation] = "0" * 64
                elif mutation == "cost_usd":
                    judgment[mutation] = 0.6
                elif mutation == "finding_id":
                    judgment["judgments"][0][mutation] = "unknown"
                else:
                    judgment["judgments"][0][mutation] = ["Invented evidence not in the capture."]
                self.write_json(judgment_path, judgment)
                result = self.run_cli("semantic-import", str(judgment_path), "--brief", str(brief_path))
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual((root / "AGENTS.md").read_bytes(), BEFORE.encode())

    def test_tampered_brief_is_rejected_even_when_returned_ids_match(self) -> None:
        root, brief, judgment = self.bound_judgment()
        brief["max_usd"] = 100
        brief_path, judgment_path = root / "brief.json", root / "judgments.json"
        self.write_json(brief_path, brief)
        self.write_json(judgment_path, judgment)
        result = self.run_cli("semantic-import", str(judgment_path), "--brief", str(brief_path))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    @staticmethod
    def unbound_judgment() -> dict[str, Any]:
        return {
            "schema_version": 1,
            "method": "independent manual test",
            "cost_usd": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "judgments": [{
                "id": "j1",
                "finding_id": "not-in-a-reviewed-report",
                "verdict": "confirm",
                "confidence": "high",
                "evidence": ["Invented passage not present in a reviewed capture."],
                "reasoning": "Synthetic forged review fixture.",
            }],
        }

    @staticmethod
    def quality_artifact(score: int) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "evaluator": {"id": "independent-test", "version": "1"},
            "generation": {"model": "offline-fixture", "settings": {}},
            "metrics": {"correct": {
                "method": "exact-reference", "version": "1",
                "scope": "task-reference", "higher_is_better": True,
            }},
            "results": [{
                "prompt_id": "p1", "prompt": "Return OK.",
                "output": "OK" if score else "wrong", "metrics": {"correct": score},
            }],
        }

    def test_regression_failure_is_a_nonzero_exit_and_writes_measurements(self) -> None:
        root = self.temporary_root()
        baseline, candidate, output = (root / name for name in ("before.json", "after.json", "result.json"))
        self.write_json(baseline, self.quality_artifact(1))
        self.write_json(candidate, self.quality_artifact(0))
        result = self.run_cli("regression", str(baseline), str(candidate), "--output", str(output))
        measured = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(measured["status"], "regressed")
        self.assertFalse(measured["passed"])
        self.assertEqual(measured["overall_quality"], "not_measured")
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_matching_quality_metrics_return_success(self) -> None:
        root = self.temporary_root()
        baseline, candidate = root / "before.json", root / "after.json"
        self.write_json(baseline, self.quality_artifact(1))
        self.write_json(candidate, copy.deepcopy(self.quality_artifact(1)))
        result = self.run_cli("regression", str(baseline), str(candidate))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["passed"])

    def test_missing_quality_baseline_cannot_report_cli_success(self) -> None:
        root = self.temporary_root()
        baseline, candidate = root / "before.json", root / "after.json"
        self.write_json(baseline, None)
        self.write_json(candidate, self.quality_artifact(1))
        result = self.run_cli("regression", str(baseline), str(candidate))
        self.assertNotEqual(result.returncode, 0, result.stdout)
        measured = json.loads(result.stdout)
        self.assertEqual(measured["status"], "unverified")
        self.assertIsNone(measured["passed"])
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
