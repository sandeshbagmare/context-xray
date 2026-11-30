"""Negative contract checks for the standalone research/build audit helper."""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AUDITOR = Path(__file__).with_name("check_site.py")
SPEC = importlib.util.spec_from_file_location("research_docs_builder", ROOT / "tools/check_docs.py")
assert SPEC is not None and SPEC.loader is not None
BUILDER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = BUILDER
SPEC.loader.exec_module(BUILDER)


class SiteAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "docs", self.root / "docs")
        self.site = self.root / "built"
        self.assertEqual(BUILDER.build_site(self.root, self.site), [])
        result = self.run_audit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def run_audit(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(AUDITOR), str(self.site),
                               "--metadata", str(self.root / "docs/seo.json"), *args],
                              capture_output=True, text=True, encoding="utf-8", check=False)

    def test_complete_build_passes_and_reports_fourteen_pages(self) -> None:
        result = self.run_audit()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["counts"]["html_pages"], 14)
        self.assertEqual(payload["counts"]["sitemap_urls"], 14)
        self.assertEqual(payload["counts"]["llms_html_urls"], 14)
        self.assertEqual(payload["counts"]["executable_js"], 0)
        self.assertTrue(payload["warnings"])

    def test_executable_script_and_malformed_jsonld_fail(self) -> None:
        path = self.site / "index.html"
        html = path.read_text(encoding="utf-8")
        html = html.replace('<script type="application/ld+json">',
                            '<script>alert(1)</script><script type="application/ld+json">invalid', 1)
        path.write_text(html, encoding="utf-8")
        result = self.run_audit()
        self.assertNotEqual(result.returncode, 0)
        errors = json.loads(result.stdout)["errors"]
        self.assertTrue(any("executable" in error for error in errors), errors)
        self.assertTrue(any("JSON-LD" in error for error in errors), errors)

    def test_broken_anchor_heading_gap_and_changed_body_fail(self) -> None:
        before = self.root / "before"
        shutil.copytree(self.site, before)
        path = self.site / "analyzers.html"
        html = path.read_text(encoding="utf-8").replace("<h1 ", "<h3 ", 1)
        html = html.replace("</h1>", "</h3>", 1)
        html = html.replace("</main>", '<a href="index.html#absent">Changed text</a></main>', 1)
        path.write_text(html, encoding="utf-8")
        result = self.run_audit("--before", str(before))
        self.assertNotEqual(result.returncode, 0)
        errors = json.loads(result.stdout)["errors"]
        for expected in ("H1", "heading gap", "missing fragment", "body text changed"):
            self.assertTrue(any(expected in error for error in errors), errors)

    def test_generated_table_keyboard_regression_fails(self) -> None:
        path = self.site / "reference.html"
        html = path.read_text(encoding="utf-8").replace('tabindex="0"', 'tabindex="-1"', 1)
        path.write_text(html, encoding="utf-8")
        result = self.run_audit()
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(any("table scroll region" in error
                            for error in json.loads(result.stdout)["errors"]))

    def test_only_explicitly_enabled_checkout_addition_is_permitted(self) -> None:
        before = self.root / "before"
        shutil.copytree(self.site, before)
        prior_page = before / "installation.html"
        prior_html = prior_page.read_text(encoding="utf-8")
        addition = ("<p>Clone the public repository to create a source checkout:</p>\n"
                    "<pre><code>git clone https://github.com/sandeshbagmare/context-xray.git\n"
                    "cd context-xray</code></pre>\n")
        self.assertEqual(prior_html.count(addition), 1)
        prior_page.write_text(prior_html.replace(addition, "", 1), encoding="utf-8")
        disallowed = self.run_audit("--before", str(before))
        self.assertNotEqual(disallowed.returncode, 0)
        allowed = self.run_audit("--before", str(before), "--allow-installation-checkout-addition")
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)
        path = self.site / "installation.html"
        html = path.read_text(encoding="utf-8")
        path.write_text(html.replace("Install and run locally", "Install and run locally modified", 1),
                        encoding="utf-8")
        changed = self.run_audit("--before", str(before), "--allow-installation-checkout-addition")
        self.assertNotEqual(changed.returncode, 0)


if __name__ == "__main__":
    unittest.main()
