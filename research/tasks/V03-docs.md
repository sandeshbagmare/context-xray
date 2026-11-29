# V03-DOCS: public content review gate and semantic exchange docs

Owner: docs_final. Updated 2026-11-29. State: done; independent content/source approval, gate-code review and browser QA received. Only the coordinator can mark verified.

## Scope and cause

The former checker validated registry IDs and structure but did not bind a review to authored text. A new unsupported sentence appended to a valid phase skill passed. The reproduction was turned into a failing subprocess regression before implementing the fix. Five initial review-gate regressions all failed against the former checker for the expected zero-exit reason.

## Change

- `tools/check_docs.py` requires `docs/reviewed-content.json`, with exact public-file byte SHA-256 hashes and known, nonempty evidence IDs. It discovers the README, all public docs (excluding builder architecture/plan/exploration and the manifest), and all portable plugin assets, so edits, additions and removals cannot silently reuse a prior content review.
- `research/reviews/V03-docs-content.json` must be authored independently, name a different reviewer from the manifest author, carry accepted/date/source-review notes, and bind the current manifest digest. Neither manifest nor review record is included in the manifest's own file list, avoiding circular hashes.
- This detects unreviewed content drift. Independent source review establishes truth. The gate does not authenticate reviewer names, inspect sources online, establish freshness, or decide semantic truth; documentation explicitly states those limits.
- README, analyzer/limitations/update/installation guides, capability registry and phase skills describe full selected captured-segment review, repeated `--segment-id`, optional `--intent-baseline`, new exact-quote observations and nullable external usage/cost declarations. No model calls, general semantic accuracy, edit authority or provider billing verification are inferred. The independent held-out prompt-quality challenge remains TP=0/FP=0/FN=2.
- Mobile CSS no longer hides primary/documentation links; links wrap and the header stacks at narrow widths. A separate browser reviewer is rechecking at 390px.
- Independent gate review found authored generated-page wrapper text lived outside the manifest. It now lives in canonical `docs/page-template.html`, covered by content review; the renderer consumes it. A renderer regression first failed against the hardcoded wrapper, then passed with the template. Independent reproduction confirms an appended template claim fails before output creation.
- Linked public assets (symlinks and Windows reparse points/junctions) are rejected during hashing and site building. This prevents traversal differences from exposing unhashed authored pages. A real approved Windows junction built successfully before the fix; the regression now rejects it before creating output.

## Validation and handoff

- `python -m unittest tests.test_docs -v`: 16 passed. Includes arbitrary appended claim, newly added public page, stale manifest approval, author self-review, missing approval/unknown evidence, prohibition on circular manifest/review entries, canonical template consumption, and linked-directory rejection.
- `python -m ruff check tools/check_docs.py tests/test_docs.py`: passed.
- `python -m mypy --strict tools/check_docs.py tests/test_docs.py`: passed, 2 source files.
- Initial full-suite attempt without `PYTHONPATH` failed imports/CLI lookup because the source package was not installed. Correct invocation with `PYTHONPATH=src` passed 250 tests, with 3 optional symlink privilege skips. This run preceded the final circular-manifest test; the 15-test docs run includes it. Coordinator will run the final integrated suite.
- Source reviewer requested two precision changes: evidence judgments use exact nonempty quotes rather than requiring entire source strings; ConInstruct detection/resolution and SCI language/vision conflict recognition are described separately. Both are fixed.
- Frozen snapshot: 39 public files, manifest SHA-256 `f2eeaf0946190f6f5d8647529d34d2e23a2591c05059de1594cbd2c6f12a166b`. Canonical source files use LF. At freeze the full docs gate reports only the absent independent record; all content hashes, registry checks and local links pass.
- Source reviewer `docs_source_review` received the frozen digest and review record contract. Do not refresh public content or hashes without re-review. Root owns final packaging asset synchronization; this task did not edit generated `src/context_xray/resources`.
- Final integrated rerun with `PYTHONPATH=src`, `python -m unittest discover -s tests -q`: 257 passed, 3 optional symlink privilege skips. This run includes the template and link-boundary changes and concurrent final integration at the time of execution.
- Independent reviewer accepted the final 39-file manifest and authored `research/reviews/V03-docs-content.json`, with source audit in `research/reviews/V03-docs-factual.md`. Fresh `python tools/check_docs.py` passes with that record.
- Actual release-tree acceptance reproduction: copy approved public tree plus README-linked security/contribution/license files and review record to a temporary directory; unchanged tree checks exit 0, append arbitrary unsupported claim to capture skill checks exit 1 with `unreviewed content drift: plugin/skills/context-xray-capture/SKILL.md`. Initial incomplete copy correctly failed missing README-local links until those linked files were copied. Canonical files were not altered.
- Fresh approved `python tools/check_docs.py --build-site <temporary-empty-dir>` exited 0 and generated 14 pages with valid local links.

Browser reviewer independently rechecked all homepage (4) and documentation (2) navigation links with actual Chromium clicks at 390px. All 14 generated pages and 35 unique internal URLs/fragments passed, no outside request attempts or browser errors. Evidence is `research/reviews/V02-browser.md` and its ignored artifact directory. This establishes the tested Chromium/local configuration only.

Independent gate reviewer rechecked approved linked-directory rejection through both `check()` and direct `build_site()`, with no output creation, plus all 16 docs tests and Ruff. The wrapper drift and traversal concerns are resolved; no remaining actionable issue was found within exact-content/procedural-review scope. No commits were made.

## Final-sweep blank-evidence precision follow-up

The coordinator's final semantic sweep found an empty/whitespace-only skill can legitimately produce an existing routing finding with a literal blank evidence string. The importer now allows an existing-finding blank quote only when it equals the entire original evidence string; a blank substring of other text is insufficient. New segment-observation quotes still must be nonblank.

Only `docs/analyzers.md` and `plugin/skills/context-xray-contradiction-review/SKILL.md` were changed to state that distinction. No registry, README, benchmark, generated resource or other public wording was changed. The 39-file final manifest digest is `d2aecad11baa5c6ca8e4e71f6890049e3e6d305e300d22122638d46c3f2eee29`.

Independent `docs_source_review` inspected the rule, confirmed all 39 hashes, ran the 21 semantic tests, and updated its separate accepted record and factual memo. Fresh author checks after approval: full documentation gate passes, 16 docs tests pass, Ruff passes. Root owns final benchmark provenance refresh and package synchronization against these frozen bytes.
