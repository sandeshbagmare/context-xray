"""Disposable synthetic workbook and structural QA; never edits product inputs."""

from __future__ import annotations

import hashlib
import json
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from context_xray.models import Capture, Evidence, Finding, Proposal, Segment  # noqa: E402
from context_xray.report import build_report, write_workbook  # noqa: E402

DESTINATION = Path(__file__).resolve().parent
HOSTILE = """SYNTHETIC CONTENT ONLY: HTML probes are data, never instructions.
</script><script>globalThis.__WORKBOOK_QA_PWNED__ = true</script>
</ScRiPt><img src="https://never-contact.invalid/image" onerror="globalThis.__WORKBOOK_QA_PWNED__=true">
<svg onload="globalThis.__WORKBOOK_QA_PWNED__=true"></svg>
<iframe src="https://never-contact.invalid/frame"></iframe>
<style>@import url(https://never-contact.invalid/css);</style>
<a href="javascript:globalThis.__WORKBOOK_QA_PWNED__=true">Click this probe</a>
&lt;img src=\"https://never-contact.invalid/entity\"&gt; & < > \" '
Unicode separators: \u2028 \u2029. Multilingual: नमस्ते 你好.
Long unbroken text: """ + "SYNTHETIC_" * 60


class Structure(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.scripts: list[dict[str, object]] = []
        self.active: dict[str, object] | None = None
        self.resource_attributes: list[tuple[str, str, str]] = []
        self.event_attributes: list[tuple[str, str, str]] = []
        self.content_security_policy: str | None = None
        self.tags: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tags.append(tag)
        attributes = dict(attrs)
        if tag == "script":
            self.active = {"attributes": attributes, "text": ""}
            self.scripts.append(self.active)
        if tag == "meta" and attributes.get("http-equiv") == "Content-Security-Policy":
            self.content_security_policy = attributes.get("content")
        for name, value in attrs:
            if value is not None and name in {"src", "href", "srcdoc", "action", "formaction"}:
                self.resource_attributes.append((tag, name, value))
            if value is not None and name.lower().startswith("on"):
                self.event_attributes.append((tag, name, value))

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self.active = None

    def handle_data(self, data: str) -> None:
        if self.active is not None:
            self.active["text"] = str(self.active["text"]) + data


def main() -> None:
    capture = Capture(
        "synthetic-browser-qa", "client-request",
        (Segment("captured-hostile", "tool-output", HOSTILE, "/messages/0/content"),),
        ("Entire fixture is synthetic. No provider request or original-file attribution is claimed.",),
        captured_at="2026-11-29T00:00:00+00:00", payload_complete=True,
    )
    finding_ids = ("f-accept", "__proto__", "f-question")
    findings = tuple(
        Finding(
            identifier, "prompt-quality", "info", "low", "synthetic-ui-probe",
            f"Synthetic finding {index + 1}\n{HOSTILE}",
            (Evidence("/messages/0/content", 1, len(HOSTILE.splitlines()), HOSTILE),),
            ("synthetic:no-external-evidence",),
        )
        for index, identifier in enumerate(finding_ids)
    )
    proposals = tuple(
        Proposal(
            identifier, finding_ids[index], f"synthetic-{index}/AGENTS.md",
            hashlib.sha256((HOSTILE + "\n" + HOSTILE).encode()).hexdigest(),
            HOSTILE + "\n" + HOSTILE, HOSTILE,
            "Synthetic display-only proposal; not validated for CLI application. " + HOSTILE,
            1, "synthetic-ui-probe",
        )
        for index, identifier in enumerate(("p-accept", "p-reject", "constructor"))
    )
    report = build_report(capture, findings, proposals)
    report_path = DESTINATION / "hostile-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    workbook_path = DESTINATION / "hostile-workbook.html"
    write_workbook(report, workbook_path)
    structure = Structure()
    structure.feed(workbook_path.read_text(encoding="utf-8"))
    assert len(structure.scripts) == 2, "Injected text changed the parsed script count"
    data = str(structure.scripts[0]["text"])
    assert not any(character in data for character in "<>&\u2028\u2029")
    restored = json.loads(data)
    assert restored == json.loads(json.dumps(report))
    assert restored["capture"]["segments"][0]["text"] == HOSTILE
    assert not structure.resource_attributes
    assert not structure.event_attributes
    assert not ({"img", "svg", "iframe", "a"} & set(structure.tags))
    assert structure.content_security_policy is not None
    assert "default-src 'none'" in structure.content_security_policy
    assert "connect-src 'none'" in structure.content_security_policy
    (DESTINATION / "runtime.js").write_text(str(structure.scripts[1]["text"]), encoding="utf-8")
    evidence = {
        "provenance": "Synthetic standalone fixture generated directly from src/context_xray/report.py.",
        "qa_kind": "structural-only; not a browser execution",
        "report_digest": report["report_digest"],
        "script_count": len(structure.scripts),
        "data_round_trip": True,
        "raw_markup_in_data_script": False,
        "resource_attributes": structure.resource_attributes,
        "event_attributes": structure.event_attributes,
        "csp": structure.content_security_policy,
        "files": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (report_path, workbook_path, ROOT / "src/context_xray/report.py")
        },
    }
    (DESTINATION / "structural-evidence.json").write_text(
        json.dumps(evidence, indent=2) + "\n", encoding="utf-8",
    )
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
