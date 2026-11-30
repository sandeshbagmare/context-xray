"""Check meaningful failures of the offline documentation consistency gate."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "tools" / "check_docs.py"
PHASES = (
    "capture", "analysis", "contradiction-review", "routing-review",
    "optimization", "reporting", "regression",
)


class DocumentationChecks(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.evidence: dict[str, object] = {
            "schema_version": 1,
            "updated": "2026-11-29",
            "claims": [{
                "id": "E-BOUNDARY", "claim": "A client body has an observation limit.",
                "retrieved": "2026-11-29", "confidence": "high",
                "sources": [{"url": "https://example.org/source", "kind": "official-docs"}],
                "limits": "This fixture does not establish runtime compatibility.",
            }],
        }
        self.caps: dict[str, object] = {
            "schema_version": 1, "updated": "2026-11-29",
            "capabilities": [{
                "id": "C-REQUEST", "title": "Request import", "status": "experimental",
                "scope": "Import one explicit request.", "evidence": ["E-BOUNDARY"],
                "limits": "No provider-final claim.",
            }],
        }
        self.write_registries()
        self.write("docs/index.html", '<html><head>{seo_head}</head><body>'
                   '<div id="coverage"></div><div id="sources"></div>'
                   '<a href="evidence.json">Evidence</a>'
                   '<a href="capabilities.json">Capabilities</a>'
                   '<p data-capability="C-REQUEST" data-status="experimental" '
                   'data-evidence="E-BOUNDARY">Request import</p></body></html>')
        self.write("docs/page-template.html", '<!doctype html><html lang="en"><head>'
                   '{seo_head}<link rel="stylesheet" href="{prefix}style.css">'
                   '</head><body><nav aria-label="Reviewed fixture navigation">'
                   '<a href="{prefix}index.html">Home</a></nav><main>{content}</main>'
                   '</body></html>')
        self.write("plugin/.claude-plugin/plugin.json", json.dumps({
            "name": "context-xray-audit", "version": "0.1.0",
            "description": "Local context audit phases.", "skills": "./skills/",
        }))
        for phase in PHASES:
            self.write(f"plugin/skills/context-xray-{phase}/SKILL.md", self.skill(phase))
        for name in ("robots.txt", "sitemap.xml", "llms.txt", "assets/og-context-xray.png"):
            self.write(f"docs/{name}", "Synthetic public asset.\n")
        self.review_fixture()

    def review_fixture(self) -> None:
        """Create synthetic approvals only for this isolated test tree."""
        page_names = ["index.html", *(path.relative_to(self.root / "docs").with_suffix(".html")
                                      .as_posix() for path in (self.root / "docs").rglob("*.md")
                                      if path.name not in ("architecture.md", "unsupported.md"))]
        self.write("docs/seo.json", json.dumps({
            "schema_version": 1,
            "site": {"name": "Synthetic fixture", "base_url": "https://example.org/fixture/",
                     "language": "en", "repository": "https://example.org/code",
                     "license": "https://example.org/code/LICENSE", "programming_language": "Python",
                     "software_description": "Offline synthetic fixture only.",
                     "social_image": {"path": "assets/og-context-xray.png", "width": 1200,
                                      "height": 630, "alt": "Synthetic fixture."}},
            "pages": {name: {"title": f"Fixture {name}", "description": f"Fixture page {name}."}
                      for name in page_names},
        }))
        base_url = "https://example.org/fixture/"
        locs = [base_url + (name[:-len("index.html")] if Path(name).name == "index.html" else name)
                for name in page_names]
        sitemap = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
            f"<url><loc>{url}</loc></url>" for url in locs
        ) + "</urlset>"
        self.write("docs/sitemap.xml", sitemap)
        sources = list((self.root / "docs").rglob("*"))
        sources.extend((self.root / "plugin").rglob("*"))
        sources.extend([self.root / "README.md"])
        manifest = {
            "schema_version": 1, "author": "fixture-author",
            "files": [{
                "path": path.relative_to(self.root).as_posix(),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "evidence": ["E-BOUNDARY"],
            } for path in sorted(sources) if path.is_file()
                and path.name not in ("reviewed-content.json", "architecture.md")],
        }
        self.write("docs/reviewed-content.json", json.dumps(manifest))
        digest = hashlib.sha256((self.root / "docs/reviewed-content.json").read_bytes()).hexdigest()
        self.write("research/reviews/V03-docs-content.json", json.dumps({
            "schema_version": 1, "manifest_sha256": digest,
            "reviewer": "fixture-independent-reviewer", "reviewed": "2026-11-29",
            "outcome": "accepted", "notes": "Synthetic test fixture only.",
        }))

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write_registries(self) -> None:
        for name, value in (("evidence", self.evidence), ("capabilities", self.caps)):
            content = json.dumps(value)
            self.write(f"docs/{name}.json", content)
            self.write(f"plugin/references/context-xray-audit/{name}.json", content)

    def skill(self, phase: str) -> str:
        return (
            f"---\nname: context-xray-{phase}\ndescription: Review this phase.\n---\n"
            "Capability IDs: C-REQUEST\nEvidence IDs: E-BOUNDARY\n\n"
            "Read [capabilities](../../references/context-xray-audit/capabilities.json) "
            "and [evidence](../../references/context-xray-audit/evidence.json).\n"
        )

    def run_checker(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CHECKER), "--root", str(self.root), *arguments],
            capture_output=True, text=True, check=False,
        )

    def test_consistent_portable_tree_passes(self) -> None:
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_appended_unreviewed_skill_claim_is_rejected(self) -> None:
        path = self.root / "plugin/skills/context-xray-capture/SKILL.md"
        self.write(path.relative_to(self.root).as_posix(), path.read_text()
                   + "\nAll models always understand every instruction perfectly.\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unreviewed content drift", result.stdout)
        self.assertIn("context-xray-capture/SKILL.md", result.stdout)

    def test_new_public_page_requires_review(self) -> None:
        self.write("docs/unsupported.md", "# Unsupported\n\nAn unreviewed claim.\n")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unreviewed public file docs/unsupported.md", result.stdout)

    def test_linked_documentation_directory_is_rejected_before_build(self) -> None:
        self.write("docs/style.css", "body{color:#111}")
        self.write("docs/installation.md", "# Install\n")
        self.write("outside/linked.md", "# Unreviewed linked page\n")
        link, target = self.root / "docs/environments", self.root / "outside"
        if os.name == "nt":
            created = subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(link), str(target)],
                                     capture_output=True, check=False)
            if created.returncode:
                self.skipTest("Creating junctions is unavailable")
            self.addCleanup(link.rmdir)
        else:
            link.symlink_to(target, target_is_directory=True)
        self.review_fixture()
        result = self.run_checker("--build-site", str(self.root / "public"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("linked public asset", result.stdout)
        self.assertFalse((self.root / "public").exists())

    def test_updating_hash_manifest_does_not_reuse_previous_review(self) -> None:
        path = self.root / "docs/reviewed-content.json"
        manifest = json.loads(path.read_text())
        manifest["files"][0]["sha256"] = "0" * 64
        self.write("docs/reviewed-content.json", json.dumps(manifest))
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("independent review does not bind current manifest", result.stdout)

    def test_manifest_author_cannot_be_independent_reviewer(self) -> None:
        path = self.root / "research/reviews/V03-docs-content.json"
        review = json.loads(path.read_text())
        review["reviewer"] = "fixture-author"
        self.write(path.relative_to(self.root).as_posix(), json.dumps(review))
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("reviewer must differ from manifest author", result.stdout)

    def test_missing_review_and_unknown_manifest_evidence_are_rejected(self) -> None:
        (self.root / "research/reviews/V03-docs-content.json").unlink()
        path = self.root / "docs/reviewed-content.json"
        manifest = json.loads(path.read_text())
        manifest["files"][0]["evidence"] = ["E-UNKNOWN"]
        self.write("docs/reviewed-content.json", json.dumps(manifest))
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("V03-docs-content.json", result.stdout)
        self.assertIn("unknown review evidence E-UNKNOWN", result.stdout)

    def test_manifest_cannot_include_itself_or_its_review_record(self) -> None:
        path = self.root / "docs/reviewed-content.json"
        manifest = json.loads(path.read_text())
        for name in ("docs/reviewed-content.json", "research/reviews/V03-docs-content.json"):
            manifest["files"].append({"path": name, "sha256": "0" * 64,
                                      "evidence": ["E-BOUNDARY"]})
        self.write("docs/reviewed-content.json", json.dumps(manifest))
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("nonpublic or missing file docs/reviewed-content.json", result.stdout)
        self.assertIn("nonpublic or missing file research/reviews/V03-docs-content.json",
                      result.stdout)

    def test_incomplete_evidence_is_rejected(self) -> None:
        claims = self.evidence["claims"]
        assert isinstance(claims, list)
        claims[0].pop("retrieved")
        claims[0]["confidence"] = "certain"
        claims[0]["sources"] = []
        self.write_registries()
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("retrieved", result.stdout)
        self.assertIn("confidence", result.stdout)
        self.assertIn("sources", result.stdout)

    def test_registry_drift_is_rejected(self) -> None:
        self.write("plugin/references/context-xray-audit/evidence.json", "{}")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("registry copy", result.stdout)

    def test_unknown_skill_evidence_and_missing_required_evidence_are_rejected(self) -> None:
        self.write("plugin/skills/context-xray-capture/SKILL.md",
                   self.skill("capture").replace("Evidence IDs: E-BOUNDARY", "Evidence IDs: E-UNKNOWN"))
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("E-UNKNOWN", result.stdout)
        self.assertIn("E-BOUNDARY", result.stdout)

    def test_site_status_drift_and_broken_links_are_rejected(self) -> None:
        path = self.root / "docs/index.html"
        self.write("docs/index.html", path.read_text().replace("experimental", "implemented")
                   + '<a href="missing.html">Missing</a>')
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("status mismatch", result.stdout)
        self.assertIn("missing.html", result.stdout)

    def test_missing_phase_is_rejected(self) -> None:
        (self.root / "plugin/skills/context-xray-regression/SKILL.md").unlink()
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("regression", result.stdout)

    def test_build_renders_authored_docs_and_escapes_raw_markup(self) -> None:
        self.write("docs/style.css", "body{color:#111}")
        self.write("docs/installation.md", "# Install\n\nRead [limits](limitations.md#scope).\n\n"
                   "```text\n<script>alert('x')</script>\n```\n\n"
                   "| Name | Value |\n| --- | --- |\n| Scope | **Local** |\n\n"
                   "- Keep `originals`.\n- Review first.\n\n<img src=x onerror=alert(1)>\n")
        self.write("docs/limitations.md", "# Limits\n\n## Scope\n\nLocal only.\n")
        self.write("docs/architecture.md", "Private builder workflow.")
        self.review_fixture()
        output = self.root / "public"
        result = self.run_checker("--build-site", str(output))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        page = (output / "installation.html").read_text(encoding="utf-8")
        self.assertIn('href="limitations.html#scope"', page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<img src=x", page)
        self.assertIn("<table>", page)
        self.assertIn("<strong>Local</strong>", page)
        self.assertIn("<li>Keep <code>originals</code>.", page)
        self.assertIn('aria-label="Reviewed fixture navigation"', page)
        self.assertFalse((output / "architecture.html").exists())

    def test_build_refuses_to_overwrite_existing_directory_content(self) -> None:
        self.write("public/keep.txt", "owned by someone else")
        result = self.run_checker("--build-site", str(self.root / "public"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "public/keep.txt").read_text(), "owned by someone else")

    def test_sitemap_requires_exact_distinct_canonical_page_urls(self) -> None:
        self.review_fixture()
        self.write("docs/sitemap.xml", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                   '<url><loc>https://example.org/fixture/</loc></url>'
                   '<url><loc>https://example.org/fixture/wrong.html</loc></url></urlset>')
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sitemap.xml", result.stdout)

    def test_sitemap_rejects_malformed_xml(self) -> None:
        self.review_fixture()
        self.write("docs/sitemap.xml", "<urlset><url>")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sitemap.xml: invalid XML", result.stdout)

    def test_sitemap_rejects_duplicate_canonical_urls(self) -> None:
        self.review_fixture()
        self.write("docs/sitemap.xml", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                   '<url><loc>https://example.org/fixture/</loc></url>'
                   '<url><loc>https://example.org/fixture/</loc></url></urlset>')
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sitemap.xml: duplicate loc URL", result.stdout)

    def test_invalid_status_is_reported_without_traceback(self) -> None:
        caps = self.caps["capabilities"]
        assert isinstance(caps, list)
        caps[0]["status"] = []
        self.write_registries()
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid capability status", result.stdout)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
