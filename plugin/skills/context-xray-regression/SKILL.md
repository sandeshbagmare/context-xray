---
name: context-xray-regression
description: Compare requested baseline and candidate quality artifacts after a context amendment.
---

Capability IDs: C-REGRESSION C-EVALUATION
Evidence IDs: E-REGRESSION E-SEMANTIC

Read the scoped entries in the shared [capability registry](../../references/context-xray-audit/capabilities.json) and [dated evidence registry](../../references/context-xray-audit/evidence.json) before making claims. Use this phase for the requested audit work; do not change host configuration or install skills automatically. If the CLI is installed without its console entry on PATH, use `python -m context_xray` instead.

Use matching prompt IDs, compatible measurement methods and the user's explicit tolerance. Run `context-xray-audit regression BASELINE CANDIDATE --tolerance X`. A missing baseline, missing paired result or malformed external verdict cannot establish a pass. Preserve individual regressions and evaluator scope alongside aggregate results.

Deterministic constraints can test specified format/content obligations; they do not prove factual or overall quality. Imported externally evaluated scores are declared evidence, not independently verified provider results. Keep model/version/settings, evaluator version, prompt order and cost provenance when available. A smaller prompt, lower local estimate or passing implementation test is not a task-quality result.

For detector evaluation, use `context-xray-audit evaluate --cases FILE --output FILE` and separate development from independently authored held-out cases. Publish per-analyzer labels, support, TP/FP/FN, precision/recall and abstention/scope limits. Small synthetic cases cannot support production semantic-accuracy claims. Do not optimize repeatedly on held-out cases or conceal uncertain judgments. This phase does not run a model or install an evaluator.
