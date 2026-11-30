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
- Authorized public repository creation returned HTTP201; ordinary push and ls-remote verify published commits at https://github.com/sandeshbagmare/context-xray. Anonymous repository API now returns200/private=false and the homepage points to the verified live Pages URL.
- Hosted run46244995057 initially passed Windows but exposed four Linux test-cleanup errors: symlinks were removed with rmdir, appropriate only for junctions. Four cleanup blocks were corrected without changing assertions, skips or production behavior; root reviewed the exact diff. Actual rerun46245382389 at826c81f now passes both full jobs: Windows259 tests/no skips, Ubuntu259/11 existing platform skips, plus lint/types/assets/docs/build.
- Independent primary-source verification confirms all four pinned action contracts and Pages artifact shape. A fresh 17-file/14-page site build and all187 project-relative links pass; Pages excludes builder research and captures. See research/reviews/P01-workflow.md for evidence and bounded scan limitations.
- Pages deployment46245384551 succeeded at826c81f. Canonical https://sandeshbagmare.github.io/context-xray/ and all17 files return200 without authentication; every served file exactly matches the validated hosted artifact. Initial raw comparison against local Windows output differed only by platform CRLF/LF conversion; final proof uses actual deployed bytes, not an assumed cross-platform hash.

## Brand, repository study and SEO closure (2026-11-30)

- Independent B02 review recomputes the selected public-repository evidence: four completed inventories, one cap failure, 84 recognized candidates, 672,095 bytes and 168,060 per-segment estimated text units in completed inventories. All 34 raw findings remained ineligible for the supported automatic edit; nothing was selected or applied. Actual provider usage, overhead, billing and task quality are not measured by this file study.
- The existing site content and qualifications were preserved through the technical-research-poster redesign and reviewed SEO metadata additions. Independent finish review found one decorative Unicode icon inconsistency; the authored SVG replacement is separately source-bound and visually cleared at 1280px and 390px. The mechanical detector ran once; advisory disclosure-line and semantic source-panel findings were adjudicated without redesign.
- The current 44-entry public manifest and 60-entry generated asset manifest are independently checked. A real subprocess regression reproduced omitted PNG/XML resources, then passed after adding those formats to the existing package/source archive allowlists. Earlier 58-entry and pre-icon 60-entry review bindings remain historical; V03-finish-icon.md supplies the current binding.
- The final local SEO audit covers all 14 canonical pages and 249 local references with no errors. Metadata/discovery and table keyboard coverage improved; search indexing, rankings, traffic, external backlinks and AI citation outcomes remain unknown. A medium controlled desktop reference-page load shift remains documented, rather than being relabeled as a field CWV pass.
- Current full unittest verification ran 273 tests in 44.035 seconds, OK with three optional file-symlink skips; strict mypy and Ruff pass. The current-tree archive/install and hosted-delivery outcomes are maintained in separate immutable per-run receipts to avoid report/artifact self-reference.
- During packaging recovery, the coordinator mistakenly replayed a one-time historical resume helper. Its guard rejected before rebuilding but its finalizer changed the old outcome status. The incident and retained old logs are recorded in ignored verification evidence; that record is not used as proof of a current build. A fresh unique verifier run is authoritative for the new artifacts.
