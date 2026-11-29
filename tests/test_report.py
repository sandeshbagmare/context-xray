"""Report accounting and offline workbook trust-boundary tests."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import asdict, replace
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from context_xray.capture import inventory, parse_request
from context_xray.models import Capture, Evidence, Finding, Proposal, Segment
from context_xray.report import build_report, report_digest, write_workbook


class ScriptCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.scripts: list[str] = []
        self.resources: list[str] = []
        self._inside = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "script":
            self._inside = True
            self.scripts.append("")
        self.resources.extend(value for key, value in attrs if key in {"src", "href"} and value)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._inside = False

    def handle_data(self, data: str) -> None:
        if self._inside:
            self.scripts[-1] += data


def fixture(message: str = "Repeated instruction.") -> tuple[Capture, Finding, Proposal]:
    capture = Capture(
        "generic", "inventory",
        (Segment("s1", "instruction", "abcd", "AGENTS.md"),
         Segment("s2", "instruction", "abcdefgh", "CLAUDE.md")),
        ("File presence does not prove loading.",),
    )
    finding = Finding(
        "f1", "duplicate", "low", "high", "exact", message,
        (Evidence("AGENTS.md", 1, 1, message),), ("local:synthetic",),
    )
    proposal = Proposal(
        "p1", "f1", "AGENTS.md", hashlib.sha256(b"abcdabcd").hexdigest(),
        "abcdabcd", "abcd", message, 1, "low",
    )
    return capture, finding, proposal


class ReportTests(unittest.TestCase):
    def test_counts_available_text_and_labels_every_saving_as_an_estimate(self) -> None:
        capture, finding, proposal = fixture()
        report = build_report(capture, (finding,), (proposal,))
        self.assertEqual(report["count_method"], "utf8_bytes_div4_ceiling")
        self.assertEqual(report["count_unit"], "estimated_tokens")
        accounting = report["token_accounting"]
        self.assertIsInstance(accounting, dict)
        assert isinstance(accounting, dict)
        self.assertEqual(accounting["total_available_text"], 3)
        self.assertEqual(accounting["potential_file_tokens_saved"], 1)
        self.assertIsNone(accounting["observed_request_tokens_saved"])
        self.assertIsNone(accounting["provider_usage_tokens"])
        shares = accounting["segments"]
        assert isinstance(shares, list)
        self.assertAlmostEqual(shares[0]["share_of_available_text"], 1 / 3)
        self.assertAlmostEqual(shares[1]["share_of_available_text"], 2 / 3)

    def test_no_proposals_does_not_invent_net_savings_accuracy_or_quality(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        costs = report["costs"]
        assert isinstance(costs, dict)
        self.assertEqual(costs["local_model_calls"], 0)
        for field in ("provider_dollars", "skill_catalog_tokens", "skill_invocation_tokens",
                      "net_savings_dollars"):
            self.assertIsNone(costs[field])
        self.assertEqual(report["accuracy"], {"status": "unknown", "measurements": None})
        self.assertEqual(report["quality"], {"status": "unknown", "measurements": None})
        accounting = report["token_accounting"]
        assert isinstance(accounting, dict)
        self.assertEqual(accounting["potential_file_tokens_saved"], 0)

    def test_empty_capture_keeps_attribution_share_undefined(self) -> None:
        capture = Capture("generic", "inventory", (Segment("s", "instruction", "", "x"),), ())
        report = build_report(capture, (), ())
        accounting = report["token_accounting"]
        assert isinstance(accounting, dict)
        self.assertEqual(accounting["total_available_text"], 0)
        self.assertIsNone(accounting["segments"][0]["share_of_available_text"])

    def test_digest_is_canonical_and_changes_when_reviewed_content_changes(self) -> None:
        digest = report_digest({"z": 1, "a": "x"})
        expected = hashlib.sha256(b'{"a":"x","z":1}').hexdigest()
        self.assertEqual(digest, expected)
        self.assertEqual(report_digest({"a": "x", "report_digest": "ignored", "z": 1}), expected)
        self.assertNotEqual(report_digest({"a": "changed", "z": 1}), expected)

    def test_rejects_duplicate_ids_and_unknown_finding_relationship(self) -> None:
        capture, finding, proposal = fixture()
        with self.assertRaises(ValueError):
            build_report(capture, (finding, finding), ())
        with self.assertRaises(ValueError):
            build_report(capture, (finding,), (proposal, proposal))
        with self.assertRaises(ValueError):
            build_report(capture, (), (proposal,))

    def test_rejects_nonfinite_accuracy_values(self) -> None:
        capture, _, _ = fixture()
        with self.assertRaises(ValueError):
            build_report(capture, (), (), accuracy={"precision": float("nan")})

    def test_capture_provenance_distinguishes_local_inventory_and_imported_request(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "AGENTS.md").write_bytes(b"\xef\xbb\xbfSYNTHETIC\r\n")
            capture = inventory(root)
        report = build_report(capture, (), ())
        provenance = report["capture_provenance"]
        assert isinstance(provenance, dict)
        self.assertEqual(provenance["observation_method"], "candidate-instruction-inventory")
        self.assertEqual(provenance["timestamp_scope"], "observation")
        self.assertEqual(capture.segments[0].text, "SYNTHETIC\r\n")
        self.assertIsNone(provenance["source_captured_at"])
        self.assertIsNone(provenance["redacted"])
        self.assertIsNone(provenance["provider_transformations_known"])
        self.assertIn("file presence", " ".join(provenance["limitations"]).lower())
        imported = parse_request({"messages": [{"role": "user", "content": "synthetic"}]})
        imported_provenance = build_report(imported, (), ())["capture_provenance"]
        assert isinstance(imported_provenance, dict)
        self.assertEqual(imported_provenance["timestamp_scope"], "import")
        self.assertIsNone(imported_provenance["source_captured_at"])
        self.assertIsNone(imported_provenance["history_resolved"])
        self.assertIn("pre-import", " ".join(imported_provenance["limitations"]))
        accounting = report["token_accounting"]
        assert isinstance(accounting, dict)
        self.assertIsNone(accounting["original_text_counts"])

    def test_imported_inventory_does_not_claim_local_file_access_or_decode(self) -> None:
        capture, _, _ = fixture()
        capture = replace(
            capture, captured_at="2026-11-29T10:00:00+00:00",
            observation_method="candidate-instruction-inventory",
        )
        imported = parse_request(json.loads(json.dumps(asdict(capture))))
        report = build_report(imported, (), ())
        provenance = report["capture_provenance"]
        assert isinstance(provenance, dict)
        self.assertEqual(provenance["observation_method"], "supplied-capture-import")
        self.assertEqual(provenance["timestamp_scope"], "unknown")
        self.assertIsNone(provenance["source_captured_at"])
        self.assertEqual(imported.level, "inventory")
        self.assertEqual(imported.segments, capture.segments)
        self.assertEqual(imported.captured_at, capture.captured_at)
        self.assertIn("no original files were read", " ".join(provenance["limitations"]))
        self.assertNotIn("BOM", " ".join(provenance["transformations"]))
        self.assertNotIn("read locally", " ".join(provenance["limitations"]))

    def test_undeclared_observation_does_not_infer_file_reads_from_inventory_level(self) -> None:
        capture, _, _ = fixture()
        provenance = build_report(capture, (), ())["capture_provenance"]
        assert isinstance(provenance, dict)
        self.assertEqual(provenance["observation_method"], "unknown")
        self.assertEqual(provenance["timestamp_scope"], "unknown")
        self.assertEqual(provenance["transformations"], [])

    def test_evidence_registry_uses_exact_packaged_source_metadata(self) -> None:
        capture, finding, _ = fixture()
        source = "https://agentskills.io/specification"
        finding = replace(finding, sources=(source, "https://unknown.test/source", "local-experiment:tests/test_analyzers.py"))
        registry = {
            "schema_version": 1,
            "claims": [{"id": "E-SKILLS", "retrieved": "2026-11-29", "confidence": "high",
                        "sources": [{"url": source, "kind": "specification"}],
                        "limits": "Format conformance does not prove host behavior."}],
        }
        with patch("context_xray.report.resources.files") as files:
            files.return_value.joinpath.return_value.read_text.return_value = json.dumps(registry)
            report = build_report(capture, (finding,), ())
        entries = report["evidence_registry"]
        assert isinstance(entries, list)
        by_source = {entry["url"]: entry for entry in entries}
        self.assertEqual(by_source[source]["retrieved"], "2026-11-29")
        self.assertEqual(by_source[source]["confidence"], "high")
        self.assertEqual(by_source[source]["kind"], "specification")
        self.assertEqual(by_source[source]["limits"], "Format conformance does not prove host behavior.")
        self.assertIsNone(by_source["https://unknown.test/source"]["retrieved"])
        self.assertEqual(by_source["https://unknown.test/source"]["confidence"], "low")
        self.assertEqual(by_source["https://unknown.test/source"]["kind"], "unknown")
        local = by_source["local-experiment:tests/test_analyzers.py"]
        self.assertEqual(local["retrieved"], "2026-11-29")
        self.assertEqual(local["confidence"], "medium")
        self.assertIn("synthetic", local["limits"].lower())

    def test_missing_or_malformed_registry_keeps_source_metadata_unknown(self) -> None:
        capture, finding, _ = fixture()
        finding = replace(finding, sources=("https://agentskills.io/specification",))
        for raw in ("{}", "not json", '{"schema_version":1,"claims":[]}',
                    '{"schema_version":1,"claims":[{"sources":null}]}'):
            with self.subTest(raw=raw), patch("context_xray.report.resources.files") as files:
                files.return_value.joinpath.return_value.read_text.return_value = raw
                entries = build_report(capture, (finding,), ())["evidence_registry"]
                assert isinstance(entries, list)
                self.assertIsNone(entries[0]["retrieved"])
                self.assertEqual(entries[0]["confidence"], "low")
        with patch("context_xray.report.resources.files", side_effect=FileNotFoundError):
            entries = build_report(capture, (finding,), ())["evidence_registry"]
            assert isinstance(entries, list)
            self.assertIsNone(entries[0]["retrieved"])

    def test_workbook_destination_hardlink_cannot_mutate_instruction_file(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            instruction = root / "AGENTS.md"
            instruction.write_bytes(b"Keep this instruction.\r\n")
            workbook = root / "workbook.html"
            os.link(instruction, workbook)
            with self.assertRaises(ValueError):
                write_workbook(report, workbook)
            self.assertEqual(instruction.read_bytes(), b"Keep this instruction.\r\n")

    def test_workbook_requires_html_artifact_path(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "AGENTS.md"
            path.write_text("Keep this instruction.", encoding="utf-8")
            with self.assertRaises(ValueError):
                write_workbook(report, path)
            self.assertEqual(path.read_text(encoding="utf-8"), "Keep this instruction.")

    def test_workbook_rejects_windows_alias_and_stream_output_names(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        with tempfile.TemporaryDirectory() as directory:
            for name in ("AGENTS.md:stream.html", "NUL.html", "COM1.html", "COM¹.html",
                         "report.html ", "trailing. /report.html"):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    write_workbook(report, Path(directory) / name)

    def test_workbook_destination_symlink_or_linked_parent_is_rejected(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real = root / "real"
            real.mkdir()
            linked = root / "linked"
            try:
                linked.symlink_to(real, target_is_directory=True)
            except OSError:
                self.skipTest("symlink creation unavailable")
            with self.assertRaises(ValueError):
                write_workbook(report, linked / "workbook.html")
            self.assertFalse((real / "workbook.html").exists())

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics")
    def test_workbook_destination_junction_parent_is_rejected(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real = root / "real"
            real.mkdir()
            linked = root / "linked"
            result = subprocess.run(["cmd", "/c", "mklink", "/J", str(linked), str(real)],
                                    capture_output=True, timeout=10)
            if result.returncode:
                self.skipTest("junction creation unavailable")
            try:
                with self.assertRaises(ValueError):
                    write_workbook(report, linked / "workbook.html")
                self.assertFalse((real / "workbook.html").exists())
            finally:
                linked.rmdir()

    def test_embedded_untrusted_report_cannot_end_json_script_or_create_resources(self) -> None:
        payload = '</script><script>globalThis.PWNED = true</script><img src="https://evil.test/x" onerror="alert(1)">&\u2028'
        capture, finding, proposal = fixture(payload)
        report = build_report(capture, (finding,), (proposal,))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workbook.html"
            write_workbook(report, path)
            parser = ScriptCollector()
            parser.feed(path.read_text(encoding="utf-8"))
        self.assertEqual(len(parser.scripts), 2)
        self.assertEqual(parser.resources, [])
        restored = json.loads(parser.scripts[0])
        self.assertEqual(restored["findings"][0]["message"], payload)
        self.assertNotIn("<", parser.scripts[0])
        self.assertNotIn(">", parser.scripts[0])
        self.assertNotIn("&", parser.scripts[0])

    def test_workbook_rejects_report_changed_after_digest_creation(self) -> None:
        capture, _, _ = fixture()
        report = build_report(capture, (), ())
        report["findings"] = ["forged"]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            write_workbook(report, Path(directory) / "workbook.html")

    @unittest.skipUnless(shutil.which("node"), "Node is needed to execute the workbook UI")
    def test_workbook_choices_export_bound_digest_and_questions_without_applying(self) -> None:
        capture, finding, proposal = fixture('<img src="https://evil.test" onerror="throw 1">')
        report = build_report(capture, (finding,), (proposal,))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "workbook.html"
            write_workbook(report, path)
            parser = ScriptCollector()
            parser.feed(path.read_text(encoding="utf-8"))
            harness = _DOM_HARNESS + "\nconst data = " + json.dumps(parser.scripts[0]) + ";\n"
            harness += "document.getElementById('report-data').textContent = data;\n"
            harness += parser.scripts[1] + "\n" + _EXPORT_CHECK
            result = subprocess.run(
                [str(shutil.which("node")), "-e", harness], check=True,
                capture_output=True, text=True, timeout=10,
            )
        exported = json.loads(result.stdout)
        self.assertEqual(exported["report_digest"], report["report_digest"])
        self.assertEqual(exported["accepted_proposal_ids"], ["p1"])
        self.assertEqual(exported["questions"], {"f1": "Why this finding?"})
        self.assertEqual(exported["decisions"]["f1"], "question")
        self.assertEqual(exported["decisions"]["p1"], "accept")


_DOM_HARNESS = r"""
const elements = [];
class Element {
  constructor(tag) { this.tagName = tag; this.children = []; this.listeners = {};
    this.attributes = {}; this.textContent = ''; this.value = ''; elements.push(this); }
  set innerHTML(value) { throw new Error('Unsafe HTML sink'); }
  setAttribute(key, value) { this.attributes[key] = value; }
  append(...children) { this.children.push(...children); }
  appendChild(child) { this.children.push(child); return child; }
  addEventListener(event, listener) { this.listeners[event] = listener; }
  remove() {}
  click() { if (this.listeners.click) this.listeners.click(); }
}
const ids = {};
const document = { createElement: tag => new Element(tag), body: new Element('body'),
  getElementById: id => ids[id] || (ids[id] = new Element('div')) };
let downloaded;
globalThis.URL = { createObjectURL: blob => { downloaded = blob; return 'blob:local'; },
  revokeObjectURL: () => {} };
"""

_EXPORT_CHECK = r"""
const controls = elements.filter(element => element.tagName === 'select');
const questions = elements.filter(element => element.tagName === 'textarea');
if (controls.length !== 2 || questions.length !== 2) throw new Error('Missing review controls');
controls[0].value = 'question';
questions[0].value = 'Why this finding?';
controls[1].value = 'accept';
document.getElementById('export-selections').click();
if (globalThis.PWNED) throw new Error('Injected content executed');
if (!downloaded) throw new Error('No selection export');
downloaded.text().then(text => process.stdout.write(text));
"""


if __name__ == "__main__":
    unittest.main()
