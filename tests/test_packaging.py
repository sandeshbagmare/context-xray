"""Exercise generated asset synchronization against real temporary projects."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ASSET_TOOL = Path(__file__).resolve().parents[1] / "tools" / "package_assets.py"


class PackagingTests(unittest.TestCase):
    def project(self, root: Path) -> None:
        """Write independently specified canonical product and builder files."""
        for directory in ("plugin/skills/capture", "docs", "benchmarks", "registries"):
            (root / directory).mkdir(parents=True)
        (root / "plugin/skills/capture/SKILL.md").write_text("Capture safely.\n", "utf-8")
        (root / "docs/index.html").write_text("<p>Public documentation</p>\n", "utf-8")
        (root / "docs/architecture.md").write_text("Builder design.\n", "utf-8")
        (root / "benchmarks/cases.json").write_text('{"cases": []}\n', "utf-8")
        (root / "registries/sources.json").write_text('{"sources": []}\n', "utf-8")

    def run_tool(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        """Run the actual builder command without mock filesystem behavior."""
        return subprocess.run(
            [sys.executable, str(ASSET_TOOL), "--root", str(root), *args],
            capture_output=True,
            text=True,
            check=False,
            timeout=20,
        )

    def test_product_assets_are_available_and_builder_docs_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            result = self.run_tool(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            resource = root / "src/context_xray/resources"
            self.assertEqual(
                (resource / "plugin/skills/capture/SKILL.md").read_text("utf-8"),
                "Capture safely.\n",
            )
            self.assertTrue((resource / "benchmarks/cases.json").is_file())
            self.assertTrue((resource / "registries/sources.json").is_file())
            self.assertFalse((resource / "docs/architecture.md").exists())
            manifest = json.loads((resource / "asset-manifest.json").read_text("utf-8"))
            self.assertEqual(manifest["schema_version"], 1)
            self.assertEqual(len(manifest["files"]), 4)
            self.assertEqual(self.run_tool(root, "--check").returncode, 0)

    def test_seo_assets_are_copied_byte_for_byte_and_hash_bound(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            assets = {
                "docs/assets/og-context-xray.png": b"\x89PNG\r\n\x1a\nfixture\x00\xff",
                "docs/sitemap.xml": b'<?xml version="1.0"?><urlset/>\n',
                "docs/robots.txt": b"User-agent: *\nAllow: /\n",
                "docs/llms.txt": b"# Public fixture\n",
            }
            for name, content in assets.items():
                source = root / name
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_bytes(content)
            result = self.run_tool(root)
            self.assertEqual(result.returncode, 0, result.stderr)
            resource = root / "src/context_xray/resources"
            manifest = json.loads((resource / "asset-manifest.json").read_text("utf-8"))
            for name, content in assets.items():
                with self.subTest(asset=name):
                    self.assertTrue((resource / name).is_file(), f"missing asset: {name}")
                    self.assertEqual((resource / name).read_bytes(), content)
                    self.assertEqual(manifest["files"][name], hashlib.sha256(content).hexdigest())
            self.assertEqual(self.run_tool(root, "--check").returncode, 0)

    def test_check_detects_changed_source_without_mutating_copies(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            self.assertEqual(self.run_tool(root).returncode, 0)
            (root / "benchmarks/cases.json").write_text('{"changed": true}\n', "utf-8")
            result = self.run_tool(root, "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("benchmarks/cases.json", result.stdout)
            self.assertEqual(
                (root / "src/context_xray/resources/benchmarks/cases.json").read_text("utf-8"),
                '{"cases": []}\n',
            )

    def test_sync_removes_obsolete_generated_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            self.assertEqual(self.run_tool(root).returncode, 0)
            source = root / "registries/sources.json"
            source.unlink()
            obsolete = root / "src/context_xray/resources/registries/sources.json"
            self.assertEqual(self.run_tool(root, "--check").returncode, 1)
            self.assertEqual(self.run_tool(root).returncode, 0)
            self.assertFalse(obsolete.exists())

    def test_check_detects_corrupted_copy_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            self.assertEqual(self.run_tool(root).returncode, 0)
            resource = root / "src/context_xray/resources"
            (resource / "docs/index.html").write_text("corrupt", "utf-8")
            (resource / "asset-manifest.json").write_text("{}", "utf-8")
            result = self.run_tool(root, "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("docs/index.html", result.stdout)
            self.assertIn("asset-manifest.json", result.stdout)

    def test_private_and_compiled_files_do_not_enter_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            (root / "plugin/.env").write_text("PRIVATE=fixture", "utf-8")
            (root / "plugin/__pycache__").mkdir()
            (root / "plugin/__pycache__/code.pyc").write_bytes(b"fixture")
            (root / "plugin/.claude-plugin").mkdir()
            (root / "plugin/.claude-plugin/plugin.json").write_text("{}", "utf-8")
            self.assertEqual(self.run_tool(root).returncode, 0)
            resource = root / "src/context_xray/resources"
            self.assertFalse((resource / "plugin/.env").exists())
            self.assertFalse((resource / "plugin/__pycache__").exists())
            self.assertTrue((resource / "plugin/.claude-plugin/plugin.json").is_file())

    def test_missing_canonical_tree_does_not_create_partial_assets(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            result = self.run_tool(root)
            self.assertEqual(result.returncode, 2)
            self.assertFalse((root / "src").exists())

    def test_linked_source_is_rejected_without_copying_outside_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.project(root)
            outside = root / "outside"
            outside.mkdir()
            (outside / "private.md").write_text("private fixture", "utf-8")
            link = root / "plugin/linked"
            try:
                os.symlink(outside, link, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    self.skipTest("directory links unavailable")
                result = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(link), str(outside)],
                    capture_output=True,
                    check=False,
                )
                if result.returncode:
                    self.skipTest("directory links unavailable")
            try:
                result = self.run_tool(root)
                self.assertEqual(result.returncode, 2)
                self.assertFalse((root / "src").exists())
            finally:
                if link.is_symlink():
                    link.unlink()
                else:
                    link.rmdir()


if __name__ == "__main__":
    unittest.main()
