"""Synthetic project-marker tests; no installed-host compatibility claims."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from context_xray.detect import detect


def link_directory(target: Path, link: Path) -> None:
    """Create a synthetic link, using a junction where symlinks need privileges."""
    try:
        os.symlink(target, link, target_is_directory=True)
    except OSError as error:
        if os.name != "nt":
            raise
        result = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True,
            check=False,
        )
        if result.returncode:
            raise OSError("neither directory symlinks nor junctions are available") from error


class DetectTests(unittest.TestCase):
    def test_empty_project_does_not_infer_an_installed_host(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(detect(Path(directory)), ())

    def test_shared_guidance_does_not_identify_a_specific_host(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_text("Synthetic guidance", encoding="utf-8")
            (root / ".agents" / "skills").mkdir(parents=True)
            candidates = detect(root)
            self.assertEqual(len(candidates), 1)
            self.assertEqual(candidates[0].environment, "generic")
            self.assertEqual(candidates[0].markers, ("AGENTS.md", ".agents/skills"))
            self.assertIn("shared", " ".join(candidates[0].limitations).lower())

    def test_specific_project_markers_have_setup_and_unknown_versions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for marker in (".codex", ".claude", ".opencode", ".cursor"):
                (root / marker).mkdir()
            (root / ".github").mkdir()
            (root / ".github" / "copilot-instructions.md").write_text(
                "Synthetic instructions", encoding="utf-8"
            )
            candidates = detect(root)
            self.assertEqual(
                tuple(item.environment for item in candidates),
                ("codex", "claude-code", "opencode", "cursor", "copilot-vscode"),
            )
            for item in candidates:
                with self.subTest(environment=item.environment):
                    self.assertEqual(item.environment_version, "unknown")
                    self.assertTrue(item.setup)
                    self.assertTrue(item.capabilities)
                    self.assertTrue(all(source.startswith("https://") for source in item.sources))
                    self.assertIn("unverified", " ".join(item.limitations).lower())

    def test_config_is_a_marker_without_parsing_its_contents(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "opencode.json").write_bytes(b"\xff\x00 not JSON")
            candidate = detect(root)[0]
            self.assertEqual(candidate.environment, "opencode")
            self.assertEqual(candidate.markers, ("opencode.json",))

    def test_excluded_and_nested_directories_do_not_identify_a_host(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "node_modules" / ".cursor").mkdir(parents=True)
            (root / "nested" / ".codex").mkdir(parents=True)
            (root / ".git" / ".claude").mkdir(parents=True)
            self.assertEqual(detect(root), ())

    def test_missing_or_non_directory_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "file").touch()
            for path in (root / "missing", root / "file"):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    detect(path)

    def test_directory_markers_must_be_directories(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".cursor").touch()
            self.assertEqual(detect(root), ())

    def test_linked_markers_are_not_followed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "project"
            root.mkdir()
            outside = base / "outside"
            outside.mkdir()
            try:
                link_directory(outside, root / ".cursor")
            except OSError as error:
                self.skipTest(f"directory links unavailable: {error}")
            try:
                self.assertEqual(detect(root), ())
            finally:
                link = root / ".cursor"
                if link.is_symlink():
                    link.unlink()
                else:
                    link.rmdir()

    def test_linked_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            outside = base / "outside"
            outside.mkdir()
            (outside / "child").mkdir()
            try:
                link_directory(outside, base / "linked")
            except OSError as error:
                self.skipTest(f"directory links unavailable: {error}")
            try:
                with self.assertRaises(ValueError):
                    detect(base / "linked")
                with self.assertRaises(ValueError):
                    detect(base / "linked" / "child")
            finally:
                link = base / "linked"
                if link.is_symlink():
                    link.unlink()
                else:
                    link.rmdir()


if __name__ == "__main__":
    unittest.main()
