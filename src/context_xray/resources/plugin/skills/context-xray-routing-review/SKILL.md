---
name: context-xray-routing-review
description: Review skill descriptions and requested task routing with explicit no-match and ambiguity cases.
---

Capability IDs: C-SKILLS C-LOCAL
Evidence IDs: E-SKILLS E-COUNTING E-SEMANTIC E-REGRESSION

Read the scoped entries in the shared [capability registry](../../references/context-xray-audit/capabilities.json) and [dated evidence registry](../../references/context-xray-audit/evidence.json) before making claims. Use this phase for the requested audit work; do not change host configuration or install skills automatically. If the CLI is installed without its console entry on PATH, use `python -m context_xray` instead.

Inspect names, descriptions and invocation evidence for the selected catalog. Distinguish invalid metadata and exact description collisions from actual dispatch quality. File presence establishes only inventory. A broad description may be a routing risk, but the host's actual selection remains unobserved without a trace.

When evaluating routing, use labeled tasks with allowed route sets, no-match, ambiguity, multiple-valid choices and abstention. Compare a baseline and keep held-out tasks separate from examples used to rewrite descriptions. Count installed description text separately from invoked instructions and resources; even explicit-invocation policies do not prove zero catalog overhead.

Recommend the smallest description change tied to a demonstrated misroute. Keep capabilities and intended scope intact. Do not install suggested skills, silently enable implicit invocation, or remove descriptions solely to reduce estimated tokens. Host selection behavior and native registration differ by host/version. Return source-linked metadata observations plus unresolved routing questions; no general semantic routing-accuracy claim follows from local lint.
