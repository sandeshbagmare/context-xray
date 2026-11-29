# Context X-Ray Audit implementation plan

Goal: installable, offline context inspection with honest capture boundaries and reviewed edits.
Spec: [architecture](architecture.md). Python, stdlib unittest, Ruff, strict mypy. Follow subagent-driven development; user has authorized execution without approval gates.

1. I01: models/tokens/capture/detect. Write and run failing parser/inventory tests, implement, run unittest and mypy; independent malformed/adversarial review. Preserve request boundaries and unknown fields; media and provider state stay unknown.
2. I02: analyzers plus cache. Write/run failing narrow-contract tests. Implement evidence-bearing exact duplication, modal opposition, missing local reference, output budget, routing metadata, prompt-quality candidates. Fresh reviewer checks scope and cache dependencies. Independent evaluator authors frozen heldout before seeing implementation.
3. I03: safe proposals/application and workbook/report. Write/run failing security tests for unknown IDs, stale files, traversal, links, XSS and no partial preflight writes. Implement and get independent security review.
4. I04: integrate CLI, evaluation/benchmark, semantic-review protocol, accounting and quality regression. Run fault injection and before/after command including zero-savings fixture. Report unknown quality/dollars honestly. No semantic call without explicit user action and cost estimate.
5. I05: package artifacts, phase skills, docs/reference/host pages, synchronization/source checks and CI. Verify installed wheel outside checkout. Write reproducible live host probe and documented limitations.
6. V01/V02: independent design/security/test/fact review, fix, rerun complete verification, fresh adversarial sweep. Final report must enumerate remaining unverified external requirements; do not mark blocked publication complete.

Review focus: malformed recursive/stateful request JSON; multi-call exports; Windows path/links/races; untrusted HTML and selection forgery; cache invalidation after references/config change; synthetic versus independent metrics; optional costs and quality unknowns; package assets available after wheel installation.
