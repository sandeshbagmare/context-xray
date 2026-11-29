"""Honest local accounting and an inert-data, offline review workbook."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from dataclasses import asdict
from datetime import date
from importlib import resources
from pathlib import Path

from context_xray.models import Capture, Finding, Proposal
from context_xray.tokens import COUNT_METHOD, count_text


def report_digest(report: dict[str, object]) -> str:
    """Fingerprint all reviewed fields except the fingerprint itself."""
    content = {key: value for key, value in report.items() if key != "report_digest"}
    canonical = json.dumps(
        content, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _capture_provenance(capture: Capture) -> dict[str, object]:
    method = capture.observation_method
    timestamp_scope = "unknown"
    if method == "candidate-instruction-inventory":
        transformations = ["Local inventory text is decoded as UTF-8 with an optional BOM removed; line endings are preserved."]
        limitation = "Inventory text is read locally; file presence does not establish model-request loading."
        if capture.captured_at:
            timestamp_scope = "observation"
    elif method == "supplied-request-import":
        transformations = ["Supplied request text is copied into segments; opaque values are serialized as JSON."]
        limitation = "Supplied content is imported; external pre-import redactions, transformations, and authenticity are unverified."
        if capture.captured_at:
            timestamp_scope = "import"
    elif method == "supplied-capture-import":
        transformations = ["Serialized capture segments are imported as supplied; source paths and declared metadata are unverified."]
        limitation = "Supplied capture metadata, timestamps, and prior transformations are unverified; no original files were read."
    else:
        transformations = []
        limitation = "The observation method is unknown; the capture level and source paths do not establish local file reads."
    return {
        "parser": "context_xray.capture",
        "parser_version": capture.parser_version,
        "observation_method": method,
        "timestamp_scope": timestamp_scope,
        "source_captured_at": None,
        "redacted": None,
        "transformations": transformations,
        "history_resolved": None,
        "provider_transformations_known": None,
        "limitations": [
            limitation,
            "Original text before external transformations is unavailable; its counts are unknown.",
        ],
    }


def _source_metadata() -> dict[str, dict[str, object]]:
    """Resolve only bundled evidence; source URLs never cause network or file reads."""
    try:
        raw = resources.files("context_xray").joinpath("resources/docs/evidence.json").read_text(
            encoding="utf-8"
        )
        if len(raw) > 1_000_000:
            return {}
        data: object = json.loads(raw)
    except (OSError, ValueError, RecursionError):
        return {}
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data.get("schema_version") != 1:
        return {}
    claims = data.get("claims")
    if not isinstance(claims, list) or len(claims) > 1000:
        return {}
    result: dict[str, dict[str, object]] = {}
    for claim in claims:
        if not isinstance(claim, dict):
            continue
        retrieved, confidence, limits = claim.get("retrieved"), claim.get("confidence"), claim.get("limits")
        sources = claim.get("sources")
        if (
            not isinstance(retrieved, str) or confidence not in ("low", "medium", "high")
            or not isinstance(limits, str) or not isinstance(sources, list)
        ):
            continue
        try:
            if date.fromisoformat(retrieved).isoformat() != retrieved:
                continue
        except ValueError:
            continue
        for source in sources:
            if not isinstance(source, dict):
                continue
            url, kind = source.get("url"), source.get("kind")
            if not isinstance(url, str) or not isinstance(kind, str):
                continue
            # A URL can support several claims; keep the first complete, dated record.
            result.setdefault(url, {"url": url, "retrieved": retrieved, "confidence": confidence,
                                    "kind": kind, "limits": limits})
    return result


def _evidence_registry(findings: tuple[Finding, ...]) -> list[dict[str, object]]:
    metadata = _source_metadata()
    entries: list[dict[str, object]] = []
    for source in sorted({source for finding in findings for source in finding.sources}):
        if source in metadata:
            entries.append(metadata[source])
        elif source == "local-experiment:tests/test_analyzers.py":
            entries.append({
                "url": source, "retrieved": "2026-11-29", "confidence": "medium",
                "kind": "experiment",
                "limits": "Scoped synthetic analyzer tests only; not independent replication or real-world semantic accuracy.",
            })
        else:
            entries.append({
                "url": source, "retrieved": None, "confidence": "low", "kind": "unknown",
                "limits": "Unresolved source metadata; cannot support a verified shipped recommendation.",
            })
    return entries


def build_report(
    capture: Capture,
    findings: tuple[Finding, ...],
    proposals: tuple[Proposal, ...],
    *,
    accuracy: dict[str, object] | None = None,
) -> dict[str, object]:
    """Build one digest-bound report; estimates never imply provider savings."""
    finding_ids = {finding.id for finding in findings}
    proposal_ids = {proposal.id for proposal in proposals}
    if len(finding_ids) != len(findings) or len(proposal_ids) != len(proposals):
        raise ValueError("Duplicate finding or proposal IDs")
    if finding_ids & proposal_ids:
        raise ValueError("Finding and proposal IDs must be distinct")
    if any(proposal.finding_id not in finding_ids for proposal in proposals):
        raise ValueError("Proposal references an unknown finding")
    counts = [count_text(segment.text) for segment in capture.segments]
    total = sum(counts)
    attributions = [
        {
            "segment_id": segment.id,
            "kind": segment.kind,
            "source": segment.source,
            "estimated_tokens": count,
            "share_of_available_text": count / total if total else None,
        }
        for segment, count in zip(capture.segments, counts, strict=True)
    ]
    report: dict[str, object] = {
        "schema_version": 1,
        "capture": asdict(capture),
        "capture_provenance": _capture_provenance(capture),
        "evidence_registry": _evidence_registry(findings),
        "findings": [asdict(finding) for finding in findings],
        "proposals": [asdict(proposal) for proposal in proposals],
        "count_method": COUNT_METHOD,
        "count_unit": "estimated_tokens",
        "token_accounting": {
            "scope": "available captured text",
            "estimated": True,
            "total_available_text": total,
            "segments": attributions,
            "potential_file_tokens_saved": sum(item.estimated_tokens_saved for item in proposals),
            "applied_file_tokens_saved": None,
            "observed_request_tokens_saved": None,
            "provider_usage_tokens": None,
            "unknown_media_tokens": None,
            "original_text_counts": None,
        },
        "accuracy": accuracy if accuracy is not None else {"status": "unknown", "measurements": None},
        "costs": {
            "local_model_calls": 0,
            "provider_dollars": None,
            "skill_catalog_tokens": None,
            "skill_invocation_tokens": None,
            "net_savings_dollars": None,
        },
        "quality": {"status": "unknown", "measurements": None},
        "limitations": [
            *capture.limitations,
            "Counts estimate UTF-8 bytes divided by four, rounded up per segment; they are not provider usage.",
            "Attribution shares cover available text only. Unavailable media and provider context remain unknown.",
            "Potential file reductions do not establish request, dollar, or downstream quality improvements.",
            "Installed skill catalog and invocation overhead are unknown unless separately measured.",
            "Local model calls are zero; unknown overhead prevents a net-savings claim.",
        ],
    }
    report["report_digest"] = report_digest(report)
    return report


def write_workbook(report: dict[str, object], path: Path) -> None:
    """Write a portable workbook that exports selections and cannot apply edits."""
    if report.get("report_digest") != report_digest(report):
        raise ValueError("Report digest is missing or does not match reviewed content")
    payload = json.dumps(report, ensure_ascii=False, allow_nan=False)
    for character, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("&", "\\u0026"),
                               ("\u2028", "\\u2028"), ("\u2029", "\\u2029")):
        payload = payload.replace(character, escaped)
    page = _HTML_PREFIX + payload + _HTML_SCRIPT
    destination = _workbook_destination(path)
    descriptor, temporary_name = tempfile.mkstemp(prefix=".context-xray-workbook-", dir=destination.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(page)
            stream.flush()
            os.fsync(stream.fileno())
        _workbook_destination(destination)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def _workbook_destination(path: Path) -> Path:
    """Reject existing aliases; checks assume a stable, user-controlled workspace."""
    destination = path.absolute()
    if destination.suffix.lower() not in (".html", ".htm"):
        raise ValueError("Workbook destination must use an .html or .htm suffix")
    reserved = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"}
    reserved.update(f"{prefix}{digit}" for prefix in ("COM", "LPT") for digit in "123456789¹²³")
    for name in destination.parts[1:]:
        if (
            name in (".", "..") or name.endswith((".", " "))
            or any(character in '<>:"|?*' or ord(character) < 32 for character in name)
            or name.split(".", 1)[0].rstrip(" ").upper() in reserved
        ):
            raise ValueError("Workbook destination contains a reserved or ambiguous path component")
    for component in (*reversed(destination.parents), destination):
        try:
            info = component.lstat()
        except FileNotFoundError:
            if component == destination:
                continue
            raise ValueError("Workbook parent directory must exist") from None
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Workbook destination cannot traverse links or reparse points")
        if component != destination and not stat.S_ISDIR(info.st_mode):
            raise ValueError("Workbook parent must be a directory")
        if component == destination and (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1):
            raise ValueError("Workbook destination must be a regular file with no hardlink aliases")
    return destination


_HTML_PREFIX = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Context X-Ray review workbook</title>
<style>
:root{color-scheme:light dark;font:16px/1.55 system-ui,sans-serif}
body{margin:auto;max-width:72rem;padding:1.25rem;overflow-wrap:anywhere}h1,h2,h3{line-height:1.2}
section{margin-block:2rem}article{border:1px solid #888;border-radius:.5rem;padding:1rem;margin-block:1rem}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:Canvas;padding:.75rem;border:1px solid #888}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto}td,th{border:1px solid #888;padding:.5rem;text-align:left}
label{display:block;margin-top:.75rem}select,textarea,button{font:inherit;max-width:100%;padding:.5rem}
textarea{width:100%;box-sizing:border-box;min-height:5rem}button{cursor:pointer}
:focus-visible{outline:3px solid Highlight;outline-offset:3px}.muted{font-size:.95rem}
</style></head><body>
<header><h1>Context X-Ray review workbook</h1>
<p>Review findings and proposed file changes. Export selections for the separate CLI apply command.</p>
<p>This workbook runs offline and never changes project files. Report contents may contain private context.</p></header>
<main id="workbook"></main>
<button type="button" id="export-selections">Export selections JSON</button>
<p id="export-status" role="status" aria-live="polite"></p>
<noscript>JavaScript is required to review choices and export selections. The JSON report remains available through the CLI.</noscript>
<script id="report-data" type="application/json">"""

_HTML_SCRIPT = r"""</script>
<script>
'use strict';
const report = JSON.parse(document.getElementById('report-data').textContent);
const workbook = document.getElementById('workbook');
const reviews = [];
function add(parent, tag, text) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = String(text);
  parent.appendChild(element);
  return element;
}
function section(title) {
  const element = add(workbook, 'section');
  add(element, 'h2', title);
  return element;
}
function details(parent, label, value) {
  const element = add(parent, 'details');
  add(element, 'summary', label);
  add(element, 'pre', value);
}
function reviewControls(parent, item, proposal) {
  const index = reviews.length;
  const choiceId = 'choice-' + index;
  const questionId = 'question-' + index;
  const label = add(parent, 'label', 'Review decision for ' + item.id);
  label.setAttribute('for', choiceId);
  const choice = add(parent, 'select');
  choice.setAttribute('id', choiceId);
  for (const [value, text] of [['review', 'Unreviewed'], ['accept', 'Accept'],
                              ['reject', 'Reject'], ['question', 'Question']]) {
    const option = add(choice, 'option', text);
    option.value = value;
  }
  choice.value = 'review';
  const questionLabel = add(parent, 'label', 'Question or review note for ' + item.id);
  questionLabel.setAttribute('for', questionId);
  const question = add(parent, 'textarea');
  question.setAttribute('id', questionId);
  reviews.push({id: item.id, proposal, choice, question});
}
const context = section('Capture boundary');
add(context, 'p', 'Environment: ' + report.capture.environment + ' | Level: ' + report.capture.level);
add(context, 'p', 'Client payload complete: ' + report.capture.payload_complete +
    ' | Effective provider context complete: ' + report.capture.effective_context_complete);
details(context, 'Capture metadata and available segments', JSON.stringify(report.capture, null, 2));
details(context, 'Capture provenance and transformations', JSON.stringify(report.capture_provenance, null, 2));
const limitations = add(context, 'ul');
for (const limitation of report.limitations) add(limitations, 'li', limitation);

const accounting = section('Available text estimates');
add(accounting, 'p', 'Method: ' + report.count_method + ' | Unit: ' + report.count_unit);
add(accounting, 'p', 'Total available text: ' + report.token_accounting.total_available_text +
    ' estimated tokens. Potential file reduction: ' + report.token_accounting.potential_file_tokens_saved +
    ' estimated tokens. Provider usage and request reduction: unknown.');
const table = add(accounting, 'table');
add(table, 'caption', 'Shares of estimated available text; unavailable content is excluded');
const head = add(table, 'thead');
const headingRow = add(head, 'tr');
for (const heading of ['Segment', 'Kind', 'Source', 'Estimated tokens', 'Share']) add(headingRow, 'th', heading);
const body = add(table, 'tbody');
for (const segment of report.token_accounting.segments) {
  const row = add(body, 'tr');
  const share = segment.share_of_available_text;
  for (const value of [segment.segment_id, segment.kind, segment.source, segment.estimated_tokens,
                       share === null ? 'Unknown' : (share * 100).toFixed(1) + '%']) add(row, 'td', value);
}
const evaluation = section('Accuracy, costs, and quality');
add(evaluation, 'p', 'Local model calls: 0. Provider dollars, skill catalog and invocation overhead, net dollar savings, and downstream quality are unknown unless separately measured.');
details(evaluation, 'Accuracy evidence', JSON.stringify(report.accuracy, null, 2));
details(evaluation, 'Cost accounting', JSON.stringify(report.costs, null, 2));
details(evaluation, 'Quality evidence', JSON.stringify(report.quality, null, 2));
details(evaluation, 'Dated source registry and evidence limits', JSON.stringify(report.evidence_registry, null, 2));

const findings = section('Findings');
if (!report.findings.length) add(findings, 'p', 'No findings in this report.');
for (const finding of report.findings) {
  const card = add(findings, 'article');
  add(card, 'h3', finding.id + ' | ' + finding.analyzer);
  add(card, 'p', finding.message);
  add(card, 'p', 'Severity: ' + finding.severity + ' | Confidence: ' + finding.confidence +
      ' | Method: ' + finding.method + ' | Experimental: ' + finding.experimental);
  add(card, 'p', 'Confidence is qualitative evidence strength, not a calibrated probability.');
  for (const evidence of finding.evidence) {
    details(card, evidence.source + ' lines ' + evidence.start_line + '-' + evidence.end_line, evidence.text);
  }
  const sources = add(card, 'ul');
  for (const source of finding.sources) add(sources, 'li', source);
  reviewControls(card, finding, false);
}
const proposals = section('Proposed file changes');
if (!report.proposals.length) add(proposals, 'p', 'No changes are eligible for automatic application.');
for (const proposal of report.proposals) {
  const card = add(proposals, 'article');
  add(card, 'h3', proposal.id + ' | ' + proposal.path);
  add(card, 'p', 'Finding: ' + proposal.finding_id + ' | Risk: ' + proposal.risk +
      ' | Potential reduction: ' + proposal.estimated_tokens_saved + ' estimated tokens');
  add(card, 'p', proposal.rationale);
  details(card, 'Original complete file', proposal.before);
  details(card, 'Proposed complete file', proposal.after);
  reviewControls(card, proposal, true);
}
document.getElementById('export-selections').addEventListener('click', () => {
  const decisions = Object.create(null);
  const questions = Object.create(null);
  const accepted = [];
  for (const review of reviews) {
    decisions[review.id] = review.choice.value;
    if (review.proposal && review.choice.value === 'accept') accepted.push(review.id);
    if (review.question.value.trim()) questions[review.id] = review.question.value.trim();
  }
  const selections = {schema_version: 1, report_digest: report.report_digest,
                      accepted_proposal_ids: accepted, questions, decisions};
  const blob = new Blob([JSON.stringify(selections, null, 2)], {type: 'application/json'});
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'context-xray-selections.json';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  document.getElementById('export-status').textContent =
    'Exported ' + accepted.length + ' accepted proposals. Project files were not changed.';
});
</script></body></html>
"""
