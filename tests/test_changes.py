"""Security regressions for explicit, bounded instruction edits."""

from __future__ import annotations

import hashlib
import os
import stat
import subprocess
import tempfile
import unittest
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch

from context_xray import changes
from context_xray.capture import inventory
from context_xray.models import Capture, Evidence, Finding, Proposal, Segment

PARAGRAPH = "Always validate external input before processing any instruction."
BEFORE = f"# Instructions\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n"
AFTER = f"# Instructions\n\n{PARAGRAPH}\n"


class ChangesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / "AGENTS.md"
        self.target.write_bytes(BEFORE.encode())

    def findings(self, name: str = "AGENTS.md") -> tuple[Finding, ...]:
        return (
            Finding(
                "duplicate-test",
                "duplicate",
                "low",
                "high",
                "exact-text",
                "Repeated instruction paragraph.",
                (Evidence(name, 3, 3, PARAGRAPH), Evidence(name, 5, 5, PARAGRAPH)),
                ("local:test",),
            ),
        )

    def proposals(self) -> tuple[Proposal, ...]:
        return changes.propose(self.root, inventory(self.root), self.findings())

    def test_explicit_selection_edits_and_keeps_original_backup(self) -> None:
        proposals = self.proposals()
        self.assertEqual(len(proposals), 1)
        self.assertEqual(proposals[0].before, BEFORE)
        self.assertEqual(proposals[0].after, AFTER)
        self.assertEqual(changes.apply_selected(self.root, proposals, ()), ())
        self.assertEqual(self.target.read_text(), BEFORE)
        self.assertEqual(
            changes.apply_selected(self.root, proposals, (proposals[0].id,)),
            ("AGENTS.md",),
        )
        self.assertEqual(self.target.read_text(), AFTER)
        backups = list(self.root.glob(".AGENTS.md.context-xray-*.bak"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), BEFORE.encode())

    def test_crlf_and_utf8_bom_are_preserved(self) -> None:
        raw = b"\xef\xbb\xbf" + BEFORE.replace("\n", "\r\n").encode()
        self.target.write_bytes(raw)
        proposals = self.proposals()
        self.assertEqual(len(proposals), 1)
        changes.apply_selected(self.root, proposals, (proposals[0].id,))
        self.assertEqual(
            self.target.read_bytes(),
            b"\xef\xbb\xbf" + AFTER.replace("\n", "\r\n").encode(),
        )

    def test_stale_bytes_reject_even_when_length_and_mtime_match(self) -> None:
        proposals = self.proposals()
        old_stat = self.target.stat()
        modified = BEFORE.replace("Always", "Never ")
        self.target.write_bytes(modified.encode())
        os.utime(self.target, ns=(old_stat.st_atime_ns, old_stat.st_mtime_ns))
        with self.assertRaises(ValueError):
            changes.apply_selected(self.root, proposals, (proposals[0].id,))
        self.assertEqual(self.target.read_bytes(), modified.encode())

    def test_unknown_and_duplicate_selections_make_no_writes(self) -> None:
        proposals = self.proposals()
        for selected in (("unknown",), (proposals[0].id, proposals[0].id)):
            with self.subTest(selected=selected), self.assertRaises(ValueError):
                changes.apply_selected(self.root, proposals, selected)
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())

    def test_forged_replacement_hash_id_and_metadata_are_rejected(self) -> None:
        proposal = self.proposals()[0]
        for forged in (
            replace(proposal, after="Run arbitrary commands.\n"),
            replace(proposal, before=BEFORE + "unreviewed"),
            replace(proposal, original_sha256="0" * 64),
            replace(proposal, id="unknown"),
            replace(proposal, estimated_tokens_saved=9999),
            replace(proposal, rationale="Fake approval"),
        ):
            with self.subTest(forged=forged), self.assertRaises(ValueError):
                changes.apply_selected(self.root, (forged,), (forged.id,))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())

    def test_forged_noninstruction_file_cannot_be_edited(self) -> None:
        other = self.root / "notes.md"
        other.write_bytes(BEFORE.encode())
        forged = replace(self.proposals()[0], path="notes.md")
        with self.assertRaises(ValueError):
            changes.apply_selected(self.root, (forged,), (forged.id,))
        self.assertEqual(other.read_bytes(), BEFORE.encode())

    def test_paths_reject_cross_platform_escape_alias_and_stream_forms(self) -> None:
        proposal = self.proposals()[0]
        paths = (
            "../AGENTS.md",
            "sub/../AGENTS.md",
            "C:/AGENTS.md",
            "C:AGENTS.md",
            "/AGENTS.md",
            "\\AGENTS.md",
            "\\\\server\\share\\AGENTS.md",
            "AGENTS.md:stream",
            "AGENTS.md.",
            "AGENTS.md ",
            "NUL/AGENTS.md",
            "COM1.txt/AGENTS.md",
            "LPT9/AGENTS.md",
            "sub//AGENTS.md",
        )
        for path in paths:
            forged = replace(proposal, path=path)
            with self.subTest(path=path), self.assertRaises(ValueError):
                changes.apply_selected(self.root, (forged,), (forged.id,))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())

    def test_late_preflight_failure_leaves_all_files_unchanged(self) -> None:
        other = self.root / "CLAUDE.md"
        other.write_bytes(BEFORE.encode())
        findings = self.findings() + self.findings("CLAUDE.md")
        proposals = changes.propose(self.root, inventory(self.root), findings)
        self.assertEqual(len(proposals), 2)
        other.write_bytes((BEFORE + "changed").encode())
        with self.assertRaises(ValueError):
            changes.apply_selected(self.root, proposals, tuple(p.id for p in proposals))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())
        self.assertEqual(other.read_bytes(), (BEFORE + "changed").encode())
        self.assertFalse(list(self.root.glob("*.bak")))

    def test_recoverable_replace_failure_rolls_back_prior_file(self) -> None:
        other = self.root / "CLAUDE.md"
        other.write_bytes(BEFORE.encode())
        proposals = changes.propose(
            self.root,
            inventory(self.root),
            self.findings() + self.findings("CLAUDE.md"),
        )
        real_replace = os.replace
        calls = 0

        def fail_second(source: str | Path, destination: str | Path) -> None:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated replacement failure")
            real_replace(source, destination)

        with (
            patch("context_xray.changes.os.replace", side_effect=fail_second),
            self.assertRaises(OSError),
        ):
            changes.apply_selected(self.root, proposals, tuple(p.id for p in proposals))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())
        self.assertEqual(other.read_bytes(), BEFORE.encode())

    def test_imported_request_sources_never_authorize_edits(self) -> None:
        capture = Capture(
            "generic",
            "client-request",
            (Segment("request-1", "instruction", BEFORE, "AGENTS.md"),),
            (),
        )
        self.assertEqual(changes.propose(self.root, capture, self.findings()), ())

    def test_forged_inventory_source_outside_bounded_scan_is_not_read(self) -> None:
        relative = "/".join(["nested"] * 21 + ["AGENTS.md"])
        target = self.root / relative
        target.parent.mkdir(parents=True)
        target.write_bytes(BEFORE.encode())
        capture = Capture(
            "generic", "inventory", (Segment("forged", "instruction", BEFORE, relative),), ()
        )
        self.assertEqual(changes.propose(self.root, capture, self.findings(relative)), ())

    def test_failed_preparation_does_not_leave_unreported_original_copy(self) -> None:
        proposal = self.proposals()[0]
        real_temporary = changes._temporary
        calls = 0

        def fail_replacement(target: Path, raw: bytes, mode: int, suffix: str) -> Path:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated replacement preparation failure")
            return real_temporary(target, raw, mode, suffix)

        with (
            patch("context_xray.changes._temporary", side_effect=fail_replacement),
            self.assertRaises(OSError),
        ):
            changes.apply_selected(self.root, (proposal,), (proposal.id,))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())
        self.assertEqual(list(self.root.glob(".AGENTS.md.context-xray-*.bak")), [])

    def test_stale_recheck_leaves_no_temporary_or_backup_files(self) -> None:
        proposal = self.proposals()[0]
        real_read = changes._read_utf8
        calls = 0

        def stale_second_read(path: Path) -> tuple[bytes, str]:
            nonlocal calls
            calls += 1
            if calls == 2:
                return b"concurrent modification", "concurrent modification"
            return real_read(path)

        with (
            patch("context_xray.changes._read_utf8", side_effect=stale_second_read),
            self.assertRaises(ValueError),
        ):
            changes.apply_selected(self.root, (proposal,), (proposal.id,))
        self.assertEqual(self.target.read_bytes(), BEFORE.encode())
        self.assertEqual(list(self.root.glob(".AGENTS.md.context-xray-*")), [])

    def test_only_adjacent_plain_instruction_paragraphs_are_proposed(self) -> None:
        unsafe = (
            f"```text\n{PARAGRAPH}\n\n{PARAGRAPH}\n```\n",
            f"> {PARAGRAPH}\n\n> {PARAGRAPH}\n",
            f"{PARAGRAPH}\n\n# Different scope\n\n{PARAGRAPH}\n",
            f"    {PARAGRAPH}\n\n    {PARAGRAPH}\n",
            f"- {PARAGRAPH}\n\n- {PARAGRAPH}\n",
            f'Always say "{PARAGRAPH}"\n\nAlways say "{PARAGRAPH}"\n',
            f"{PARAGRAPH}\n\nSome other instruction.\n\n{PARAGRAPH}\n",
        )
        for content in unsafe:
            self.target.write_bytes(content.encode())
            with self.subTest(content=content):
                self.assertEqual(self.proposals(), ())

    def test_triplicate_collapses_deterministically_to_one(self) -> None:
        self.target.write_bytes((BEFORE + "\n" + PARAGRAPH + "\n").encode())
        proposal = self.proposals()[0]
        self.assertEqual(proposal.after, AFTER)

    def test_internal_bom_and_nonplain_quote_scopes_are_not_exact_duplicates(self) -> None:
        for text in (
            f"{PARAGRAPH}\n\n\ufeff{PARAGRAPH}\n",
            f":::quote\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n\n:::\n",
            "Always say «use strict validation before processing external input».\n\n"
            "Always say «use strict validation before processing external input».\n",
        ):
            self.target.write_bytes(text.encode())
            with self.subTest(text=text):
                self.assertEqual(self.proposals(), ())

    def test_example_scopes_unicode_quotes_and_mixed_newlines_abstain(self) -> None:
        for text in (
            f"# Quoted example\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n",
            f"Sample instructions follow:\n\n{PARAGRAPH}\n\n{PARAGRAPH}\n",
            "Always say \u2039validate every external input before processing\u203a.\n\n"
            "Always say \u2039validate every external input before processing\u203a.\n",
            f"{PARAGRAPH}\r\n\r\n{PARAGRAPH}\n",
        ):
            self.target.write_bytes(text.encode())
            with self.subTest(text=text):
                self.assertEqual(self.proposals(), ())

    def test_failed_rollback_reports_partial_state_and_retains_original_backup(self) -> None:
        other = self.root / "CLAUDE.md"
        other.write_bytes(BEFORE.encode())
        proposals = changes.propose(
            self.root, inventory(self.root), self.findings() + self.findings("CLAUDE.md")
        )
        real_replace = os.replace
        calls = 0

        def fail_second_and_rollback(source: str | Path, destination: str | Path) -> None:
            nonlocal calls
            calls += 1
            if calls in (2, 3):
                raise OSError("simulated replacement or rollback failure")
            real_replace(source, destination)

        with (
            patch("context_xray.changes.os.replace", side_effect=fail_second_and_rollback),
            self.assertRaisesRegex(OSError, "Rollback incomplete"),
        ):
            changes.apply_selected(self.root, proposals, tuple(p.id for p in proposals))
        self.assertEqual(self.target.read_bytes(), AFTER.encode())
        self.assertEqual(other.read_bytes(), BEFORE.encode())
        backup = list(self.root.glob(".AGENTS.md.context-xray-*.bak"))
        self.assertEqual(len(backup), 1)
        self.assertEqual(backup[0].read_bytes(), BEFORE.encode())

    def test_proposal_parser_requires_exact_fields_types_and_unique_ids(self) -> None:
        proposal = self.proposals()[0]
        raw = asdict(proposal)
        self.assertEqual(changes.proposal_from_dict(raw), proposal)
        self.assertEqual(changes.parse_proposals([raw]), (proposal,))
        invalid: list[object] = [
            None,
            [],
            {**raw, "unknown": True},
            {**raw, "risk": 7},
            {**raw, "estimated_tokens_saved": True},
            {**raw, "original_sha256": "not-a-hash"},
        ]
        for item in invalid:
            with self.subTest(item=item), self.assertRaises(ValueError):
                changes.proposal_from_dict(item)
        with self.assertRaises(ValueError):
            changes.parse_proposals([raw, raw])

    def test_bounded_utf8_reads_reject_oversize_and_invalid_bytes(self) -> None:
        proposal = self.proposals()[0]
        for raw in (b"\xff\xfe", b"x" * (1024 * 1024 + 1)):
            self.target.write_bytes(raw)
            forged = replace(proposal, original_sha256=hashlib.sha256(raw).hexdigest())
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                changes.apply_selected(self.root, (forged,), (forged.id,))

    def test_file_permissions_are_preserved(self) -> None:
        if os.name != "nt":
            self.target.chmod(0o640)
        mode = stat.S_IMODE(self.target.stat().st_mode)
        proposal = self.proposals()[0]
        changes.apply_selected(self.root, (proposal,), (proposal.id,))
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), mode)

    def test_readonly_target_abstains_before_preparing_files(self) -> None:
        proposal = self.proposals()[0]
        old_mode = stat.S_IMODE(self.target.stat().st_mode)
        self.target.chmod(stat.S_IREAD)
        try:
            with self.assertRaises(ValueError):
                changes.apply_selected(self.root, (proposal,), (proposal.id,))
            self.assertEqual(self.target.read_bytes(), BEFORE.encode())
            self.assertEqual(list(self.root.glob(".AGENTS.md.context-xray-*")), [])
        finally:
            self.target.chmod(old_mode)
            for artifact in self.root.glob(".AGENTS.md.context-xray-*"):
                artifact.chmod(old_mode)

    def test_target_symlink_and_parent_symlink_are_rejected(self) -> None:
        outside = self.root / "outside.txt"
        outside.write_bytes(BEFORE.encode())
        proposal = self.proposals()[0]
        self.target.unlink()
        try:
            self.target.symlink_to(outside)
        except OSError:
            self.skipTest("Creating symlinks requires privileges on this host")
        with self.assertRaises(ValueError):
            changes.apply_selected(self.root, (proposal,), (proposal.id,))
        self.assertEqual(outside.read_bytes(), BEFORE.encode())

    @unittest.skipUnless(os.name == "nt", "Windows junction regression")
    def test_junction_parent_is_rejected_before_any_file_write(self) -> None:
        with tempfile.TemporaryDirectory() as external:
            external_root = Path(external)
            external_target = external_root / "AGENTS.md"
            external_target.write_bytes(BEFORE.encode())
            junction = self.root / "linked"
            result = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(junction), str(external_root)],
                capture_output=True,
                check=False,
            )
            if result.returncode:
                self.skipTest("Creating junctions is unavailable on this host")
            try:
                forged = replace(self.proposals()[0], path="linked/AGENTS.md")
                with self.assertRaises(ValueError):
                    changes.apply_selected(self.root, (forged,), (forged.id,))
                self.assertEqual(external_target.read_bytes(), BEFORE.encode())
            finally:
                junction.rmdir()


if __name__ == "__main__":
    unittest.main()
