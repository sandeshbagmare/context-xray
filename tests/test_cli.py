"""End-to-end command contracts without a model service."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "context_xray", *args],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_help(self) -> None:
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("analyze", result.stdout)

    def test_analyze_writes_inspectable_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text(
                "Always run tests.\nNever run tests.\n", encoding="utf-8"
            )
            result = self.run_cli("analyze", str(root), "--output", str(root / "out"))
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(
                (root / "out" / "results.json").read_text(encoding="utf-8")
            )
            self.assertEqual(report["schema_version"], 1)
            self.assertTrue((root / "out" / "workbook.html").is_file())
            self.assertTrue((root / "out" / "status.json").is_file())

    def test_malformed_request_is_short_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            request = Path(directory) / "bad.json"
            request.write_text('{"messages": true}', encoding="utf-8")
            result = self.run_cli("capture", str(request))
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)

    def test_selection_digest_cannot_be_replayed_against_other_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = root / "report.json"
            selection = root / "selection.json"
            report.write_text(
                '{"report_digest":"fake","proposals":[]}', encoding="utf-8"
            )
            selection.write_text(
                '{"schema_version":1,"report_digest":"other",'
                '"accepted_proposal_ids":[],"questions":{},"decisions":{}}',
                encoding="utf-8",
            )
            result = self.run_cli(
                "apply", str(report), str(selection), "--root", str(root)
            )
            self.assertNotEqual(result.returncode, 0)
