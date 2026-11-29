---
name: context-xray-analysis
description: Run a requested local context audit and interpret evidence-bearing analyzer candidates.
---

Capability IDs: C-LOCAL C-REQUEST
Evidence IDs: E-SEMANTIC E-REGRESSION E-BOUNDARY E-COUNTING

Read the scoped entries in the shared [capability registry](../../references/context-xray-audit/capabilities.json) and [dated evidence registry](../../references/context-xray-audit/evidence.json) before making claims. Use this phase for the requested audit work; do not change host configuration or install skills automatically. If the CLI is installed without its console entry on PATH, use `python -m context_xray` instead.

Run `context-xray-audit analyze PATH --output DIR` on an explicit inventory root or single-call capture artifact. Inspect findings with their exact evidence passages, method, qualitative confidence and experimental flag. Summarize the observation boundary before totals.

Distinguish exact duplication and missing local references from lexical contradiction, metadata routing and prompt-quality hypotheses. A policy size threshold indicates excess over that threshold; it does not prove attention loss. A candidate's existence is not a supported semantic conclusion. Abstain when subject, scope, quoting, conditions or intended behavior are absent.

For explicitly requested broader review, the separate semantic-plan handoff can include all captured text even when no local findings exist. Select captured segments with repeated `--segment-id ID`, and supply `--intent-baseline "intended behavior"` only from an actual intended-behavior baseline. Findings retain their own evidence in that handoff. Inspect the brief before sharing; any external invocation remains separate. New imported observations require exact selected-segment quotes and hashes and remain experimental declarations without edit authority.

Use the report's named counting method and denominator. The default UTF-8 bytes divided by four, rounded up, is a deterministic text estimate. Unobserved media/provider state is uncounted, not zero cost. No model or network call is needed for this phase; the command does not install anything or edit instruction files. Deliver actionable candidates and limitations, then let the user select any separate changes.
