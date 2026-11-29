---
name: context-xray-contradiction-review
description: Review opposed instruction passages when a context audit needs semantic contradiction adjudication.
---

Capability IDs: C-LOCAL C-SEMANTIC
Evidence IDs: E-SEMANTIC E-REGRESSION E-COUNTING

Read the scoped entries in the shared [capability registry](../../references/context-xray-audit/capabilities.json) and [dated evidence registry](../../references/context-xray-audit/evidence.json) before making claims. Use this phase for the requested audit work; do not change host configuration or install skills automatically. If the CLI is installed without its console entry on PATH, use `python -m context_xray` instead.

Start from both original passages and their source coordinates, roles and scope. Check whether their subject, action, condition, quantifier, time and authority actually coincide. Distinguish examples or quoted adversarial text from operative instructions. Similarity, opposite words and competing role names are candidate signals; none proves a contradiction. Preserve both passages in the verdict and explain any scope or precedence resolution.

Ask for the intended behavior baseline only when the requested intent-drift judgment depends on missing intent. Do not infer the user's original intent from the current prompt alone. Return supported, unsupported or uncertain review with evidence and qualitative confidence; retain disagreement rather than inventing a numeric probability.

For an explicitly requested external review, `context-xray-audit semantic-plan REPORT --max-usd X --output review-plan.json` prepares a bounded brief containing all captured segments and supplied findings. Repeat `--segment-id ID` to select captured segments, and pass `--intent-baseline "intended behavior"` when reviewing intent drift. Finding evidence remains in the brief. Inspect its text before sharing it externally. A legacy finding-only report supports finding adjudication without new segment observations.

The plan makes no provider call; a spending cap is not evidence of provider price or usage and does not authorize an external run. `context-xray-audit semantic-import judgments.json --brief review-plan.json --output reviewed.json` validates a separately obtained artifact against the brief/report identities. New observations use `finding_id: null`, a supported kind, and evidence objects containing a selected segment ID, its content hash, and an exact nonblank quote. Contradictions need two distinct passages; intent drift needs the explicit baseline. Existing-finding judgments use their finding ID and exact quotes from its evidence text. An empty or whitespace-only quote must exactly equal an entire original evidence string; a blank substring is insufficient. Unknown declared cost and usage remain null; known costs must fit the cap. Optional model/version, method and limitations remain reviewer declarations. Imported judgments stay experimental and unverified, generate no proposals and authorize no edits. Keep general semantic accuracy experimental; do not edit source files in this phase.
