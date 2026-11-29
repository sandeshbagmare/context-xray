"""Project cost accounting must retain overhead and the actual applied boundary."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProjectBenchmarkTests(unittest.TestCase):
    def test_real_project_workflow_reports_zero_negative_and_observed_reduction(self) -> None:
        # Catches counting candidate skills as loaded, hypothetical edits, and omitted overhead.
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result"
            completed = subprocess.run(
                [sys.executable, "tools/benchmark_project.py", "--output", str(output)],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads((output / "project-net-cost.json").read_text(encoding="utf-8"))
            cases = {case["id"]: case for case in report["cases"]}
            plain = cases["unmodified-cli-only"]
            overhead = cases["unmodified-declared-skill-load"]
            edited = cases["injected-duplicate-declared-skill-load"]
            self.assertEqual(plain["accounting"]["net_text_estimate_n1"], 0)
            self.assertEqual(plain["applied_paths"], [])
            self.assertEqual(overhead["instruction_reduction_estimate"], 0)
            self.assertLess(overhead["accounting"]["net_text_estimate_n1"], 0)
            self.assertGreater(edited["instruction_reduction_estimate"], 0)
            self.assertEqual(edited["applied_paths"], ["AGENTS.md"])
            self.assertEqual(edited["after_agents_sha256"], plain["before_agents_sha256"])
            self.assertEqual(edited["candidate_inventory_before"]["file_count"], 8)
            self.assertEqual(edited["declared_loaded_instruction_paths"], ["AGENTS.md"])
            self.assertEqual(overhead["overhead"], edited["overhead"])
            for case in cases.values():
                self.assertEqual(case["accounting"]["n"], 1)
                for key in ("provider_request_tokens", "provider_dollars", "net_dollars",
                            "task_semantic_quality"):
                    self.assertIsNone(case[key])
                self.assertGreaterEqual(case["elapsed_local_seconds"], 0)
            sources = {item["source_path"]: item for item in report["source_snapshots"]}
            for snapshot in sources.values():
                raw = snapshot["text"].encode("utf-8")
                self.assertEqual(hashlib.sha256(raw).hexdigest(), snapshot["sha256"])
                self.assertEqual(len(raw), snapshot["utf8_bytes"])
            self.assertEqual(len(sources), 18)
            markdown = (output / "project-net-cost.md").read_text(encoding="utf-8")
            self.assertIn("utf8_bytes_div4_ceiling", markdown)
            self.assertIn("No provider billing", markdown)

    def test_accounting_charges_overhead_once_and_exposes_amortization_assumption(self) -> None:
        # Catches sign errors, rounding to a premature breakeven, and repeated overhead omission.
        from tools.benchmark_project import account

        self.assertEqual(account(12, 10, 20, 7), {
            "n": 1,
            "gross_text_reduction_estimate": 12,
            "overhead_estimate": 37,
            "net_text_estimate_n1": -25,
            "one_time_overhead_breakeven_n": 4,
            "net_text_estimate_at_breakeven": 11,
            "recurring_same_overhead_net_per_request_estimate": -25,
        })
        self.assertIsNone(account(0, 10, 20, 7)["one_time_overhead_breakeven_n"])
        self.assertEqual(account(0, 0, 0, 0)["one_time_overhead_breakeven_n"], 1)

    def test_accounting_rejects_invalid_estimates_instead_of_creating_savings(self) -> None:
        from tools.benchmark_project import account

        for invalid in (-1, True, 1.5):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                account(invalid, 0, 0, 0)

    def test_selected_description_is_only_in_catalog_not_invoked_body(self) -> None:
        # Catches charging the selected YAML description again as invocation text.
        from tools.benchmark_project import skill_parts

        name, description, body = skill_parts(
            "---\r\nname: sample\r\ndescription: Route a task.\r\n---\r\n\r\nRead inputs.\r\n"
        )
        self.assertEqual((name, description, body),
                         ("sample", "Route a task.", "\r\nRead inputs.\r\n"))

    def test_existing_output_directory_is_rejected_without_touching_its_contents(self) -> None:
        # Catches a benchmark rerun overwriting a source or a previous result.
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            marker = output / "project-net-cost.json"
            marker.write_text("preserve me", encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, "tools/benchmark_project.py", "--output", str(output)],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("already exists", completed.stderr)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve me")
            self.assertFalse((output / "project-net-cost.md").exists())

    @unittest.skipUnless(os.name == "nt", "Windows junction boundary regression")
    def test_output_below_a_junction_does_not_create_external_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root / "outside"
            outside.mkdir()
            junction = root / "linked"
            linked = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(junction), str(outside)],
                capture_output=True, check=False,
            )
            if linked.returncode:
                self.skipTest("Creating junctions is unavailable on this host")
            try:
                completed = subprocess.run(
                    [sys.executable, "tools/benchmark_project.py", "--output",
                     str(junction / "result")],
                    cwd=ROOT, capture_output=True, text=True, check=False,
                )
                self.assertEqual(completed.returncode, 2, completed.stdout)
                self.assertIn("links or reparse points", completed.stderr)
                self.assertEqual(list(outside.iterdir()), [])
            finally:
                junction.rmdir()


if __name__ == "__main__":
    unittest.main()
