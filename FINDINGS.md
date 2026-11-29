# Evidence index

Retrieval date: 2026-11-29 unless specified otherwise. Each finding must include source URLs, source kind, confidence, limits, and recorded search queries. Research agents own separate `research/findings/<ID>.md` files; the coordinator indexes them here. Experimental observations must name the command/input and saved output.

Research outputs are available under research/findings/R01.md through R09.md, with additional source-level and independent reviews under research/reviews/. docs/exploration.md indexes the bounded survey, its queries and remaining coverage gaps. The previous interruption left this index and the task queue stale; resumption repaired them before the final integration wave.

## Resumption sweep (2026-11-29)

- Fresh integrated tests: 204 methods, one stale cache-fixture error and three symlink privilege skips; Ruff and strict mypy pass. This is not a passing release snapshot.
- Independent code review reproduced analyze input/output collision data loss and benchmark output validation occurring after an unsafe write. Sources: research/reviews/V02-code.md and research/tasks/V03-cli.md; fixes and re-review required.
- Acceptance review identifies missing final report, realistic net-cost evidence and a semantic handoff limited to existing findings. Sources: research/reviews/V02-acceptance.md and research/tasks/V03-semantic.md.
- Existing heldout synthetic precision/recall and zero-savings experiment remain published without retuning labels. Real provider billing, broad semantic accuracy and downstream answer quality remain unknown.

## Verified correction wave and final sweep (2026-11-29)

- Six code/security findings and two product browser findings are independently resolved. All before/after reproductions and correction commands remain in V02-code.md and V02-browser.md; original findings are not deleted from the record.
- Final coordinator full unittest run: 259 tests in 26.810 seconds, OK, three optional file-symlink privilege skips. Ruff passes src/tests/tools; strict mypy passes 14 source modules. Actual junction/NTFS stream tests executed.
- Public source review approves 39 exact documentation/skill files. Appended or new unreviewed prose fails the gate. Review records supply source assessment; hashes alone do not verify truth or authenticate reviewers.
- Project-derived cost scenarios retain 0, -5604 and -5496 net estimated text units at N=1; the controlled edit saves 108 loaded-instruction units before overhead. Provider usage/dollars/quality remain null. Exact source/provenance is embedded in benchmarks/fixtures/project-net-cost.json.
- Corrected-source offline package build and isolated installed commands pass. A final archival rerun embeds final reports; see V02-packaging.md. Git byte normalization is disabled; staged blobs were byte-equal to the reviewed files.
- New independent V04 sweep found a valid empty-skill routing finding has empty evidence, which the semantic handoff rejected. The narrow correction is independently verified through actual CLI on four literal blank passages; 22 mismatch variants and blank new observations reject. Updated docs39 hashes are independently reapproved; current docs/assets gates pass. No unresolved production-code defect remains in the reviewed beta scope.

## Publication access restored (2026-11-29)

- GitHub CLI and Git Credential Manager both authenticate; authenticated GET /user verifies sandeshbagmare. No new sign-in, token persistence, or credential replacement was needed.
- Authorized public repository creation returned HTTP201; ordinary push and ls-remote verify initial main commit 8faf582e20d662f7d9d27eee8872830f0e9e1d8c at https://github.com/sandeshbagmare/context-xray. Pages workflow configuration is accepted; public delivery is still pending verification.
- Hosted run46244995057 passed the Windows3.14 job, including tests/lint/types/docs/build. Ubuntu3.11 ran259 tests and exposed four cleanup errors: POSIX directory symlinks were removed with rmdir, appropriate only for the Windows junction branch. The four cleanup blocks now unlink symlinks and retain rmdir for junctions. All48 focused tests pass locally (one existing privilege skip), and root reviewed the exact diff; no assertions, skips or production behavior changed. Actual hosted Linux verification is pending.
- Independent primary-source verification confirms all four pinned action contracts and Pages artifact shape. A fresh 17-file/14-page site build and all187 project-relative links pass; Pages excludes builder research and captures. See research/reviews/P01-workflow.md for evidence and bounded scan limitations.
