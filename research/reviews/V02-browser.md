# V02 independent browser review

Reviewer: browser_qa (independent of product implementation). Date: 2026-11-29.

Scope: generated offline workbook and a fresh static documentation build, executed in installed Playwright Chromium 158.0.8127.18 on Windows. Synthetic data only. No production files were edited by this reviewer. Browser artifacts and executable verification scripts are local, ignored files under `.verification/browser-qa/`. Fresh checks at 08:24 UTC passed after both production UI fixes. The research-fixture issue was subsequently fixed and verified as recorded in the addendum; no finding in this review remains open. Source fingerprints are in `source-hashes.json` in the artifact directory.

## Reproduced findings

### BROWSER-01 — Long unbroken report text causes page-wide horizontal overflow (P2)

Status: fixed by the report implementation owner; independently rechecked in real Chromium at 08:24 UTC. `body` now inherits `overflow-wrap:anywhere`. Document width is exactly 1,280 pixels at desktop and 390 pixels at mobile, including with every details disclosure expanded. No message/rationale paragraph overflows. All security/export/keyboard checks still pass.

Reproduction: generate the synthetic hostile fixture in `research/experiments/browser-qa/generate_fixture.py`; open its workbook in Chromium at 1280×900 or 390×844. Finding messages and proposal rationales include `SYNTHETIC_` repeated 60 times. Those fields render as ordinary paragraphs, while the stylesheet only adds `overflow-wrap:anywhere` to `pre` elements. The document becomes 5,261 pixels wide at the desktop viewport and 5,217 pixels wide on mobile; the long text extends beyond the card and viewport. All six message/rationale paragraphs have `scrollWidth:5180`.

Before evidence: `.verification/browser-qa/browser-evidence-before-fix.json` and `workbook-mobile-before-fix.png`. After evidence: `browser-evidence.json` and `workbook-mobile-overflow.png` (the latter retains its original filename but shows the fixed layout).

### BROWSER-02 — Responsive CSS removes documentation navigation with no replacement (P2)

Status: fixed by the documentation owner; independently rechecked in real Chromium at 08:24 UTC. All four homepage navigation links and both generated documentation links are visible at 390 pixels. Actual clicks on each reach their intended page/fragment. Both page widths remain exactly 390 pixels, and desktop navigation continues to work.

Reproduction: build with `python tools/check_docs.py --build-site .verification/browser-qa/site`; open `installation.html` at 390×844. Its Documentation navigation contains Coverage and Evidence, but both have `display:none` and `checkVisibility():false`; no menu or replacement navigation is present. At 1280 pixels both links are visible and their clicks work. The shared rule `.topbar nav>a:not(.button){display:none}` at widths at most 900 pixels also removes Workflow, Coverage and Evidence on the homepage. Readers of documentation lose those header navigation paths on tablet/mobile.

Before evidence: `.verification/browser-qa/docs-browser-evidence-before-fix.json` and `docs-mobile-installation-before-fix.png`. After evidence: `docs-browser-evidence.json`, `docs-mobile-installation.png` and `docs-mobile-homepage.png`. The fresh documentation build has correctly wrapped tables; a suspected table overflow from an older build was not reproduced and is not a finding.

### BROWSER-03 — QA fixture aborts on tuple-versus-array comparison (P3, research tooling)

Status: fixed and verified; see addendum below.

Reproduction: run the fixture generator. At `assert restored == report`, JSON-decoded arrays are compared with the original dataclass tuple fields, so the generator exits with `AssertionError`. The report and workbook were written before that assertion, allowing actual browser QA to continue, but the script does not reach `runtime.js` or `structural-evidence.json` output. This concerns the research fixture, not the product renderer. Compare normalized JSON values or independently verify round-trip fields instead.

## Executed workbook checks

Command: `node .verification/browser-qa/run-browser-qa.cjs` exited 0 after fresh workbook regeneration at 08:24 UTC. It used the real renderer, browser controls and download handler, without replacing the handler or intercepting Blob creation.

- All six finding/proposal selectors initially read Unreviewed. A real default download had no accepted proposals.
- Every decision selector and note textbox had a unique accessible label, including IDs `__proto__` and `constructor`.
- ArrowDown changed the first selector to Accept; Tab moved focus to its associated note.
- Script terminators, script elements, image/onerror, SVG/onload, iframe, stylesheet imports, javascript links, entity syntax, Unicode separators and multilingual text stayed inert. Browser DOM contained only the two intended script elements and no injected image/SVG/iframe/link elements. The first finding message exactly matched the source string.
- A real download after accepting only finding `f-accept` still had `accepted_proposal_ids:[]`.
- Mixed decisions exported only `p-accept`; Reject and Question never authorized proposals. All decisions, prototype-looking keys, and trimmed hostile Unicode notes survived the actual downloaded JSON.
- All three current downloaded files bound the exact report digest `413a77bad216338b0c3ee88e5ec998d356833a96afd03591d241ed14af53c5de`; schema version was 1. Earlier evidence preserves the preceding report digest.
- No HTTP(S) request attempts, browser page errors or console errors occurred. An HTTP(S) route guard would have recorded and blocked any attempt. The only workbook request was the local HTML file.

Downloads: `default-selections.json`, `finding-only-selections.json`, `mixed-selections.json` under the ignored artifact directory.

## Executed docs checks

Initial commands: `python tools/check_docs.py --build-site .verification/browser-qa/site`, then `node .verification/browser-qa/run-docs-browser-qa.cjs`, both exited 0. The final post-fix build used `tools.check_docs.build_site` directly into new `.verification/browser-qa/site-fixed` (returned no build errors), then `node .verification/browser-qa/run-docs-browser-qa.cjs site-fixed` exited 0. The direct builder call kept browser verification independent of the release verification record being assembled concurrently. The browser accessed the static build through an ephemeral loopback-only server.

- All 14 rendered pages returned HTTP 200 with one main landmark, one H1 and loaded CSS.
- All 35 unique internal browser URLs in the final build returned HTTP 200 and all referenced fragments existed. An independent scan of the prior build found 184 local references with no missing targets/fragments; external source availability was deliberately outside scope.
- Actual clicks followed primary Coverage/Evidence links, Get started, and the documentation Coverage link to the intended destinations.
- Evidence disclosure opened by click and closed by keyboard Enter.
- Skip to content was reachable by Tab and followed the correct content fragment; the next Tab entered a link in main content.
- At 390 pixels, the fresh reference page and homepage remained 390 pixels wide. Reference tables were inside scrolling wrappers.
- No external request attempts, page errors or console errors occurred.

## Limits

This is one installed Chromium engine, synthetic report data, and local site delivery. It does not establish other-browser compatibility, public deployment, real provider capture, representative accessibility conformance, analyzer accuracy, or CLI application safety. The synthetic proposals are display probes and were never applied. Chrome-channel CLI setup was unavailable and CLI daemon sessions closed immediately; the existing installed Playwright Node API successfully executed the real browser in one process without installs or user-profile attachment.

## Addendum — reproducible fixture correction

The coordinator authorized a one-line research-only fix: the round-trip assertion now compares `restored` with `json.loads(json.dumps(report))`, preserving complete value comparison while normalizing Python tuples to JSON arrays. No renderer or other production code changed.

The generator's unchanged `main()` entrypoint was run via `runpy.run_path` with only its `DESTINATION` redirected to `.verification/browser-qa/fixture-fixed-run/`. It exited 0 and wrote all four intended artifacts, including `runtime.js` and `structural-evidence.json`. Structural evidence reports exactly two scripts, successful complete data round trip, no raw markup in the data script, no resource/event attributes, and the expected offline CSP. Its report digest is `413a77bad216338b0c3ee88e5ec998d356833a96afd03591d241ed14af53c5de`, matching the independently exercised browser report above. The existing browser evidence, screenshots and three selection exports were preserved.

`ruff check src research/experiments/browser-qa/generate_fixture.py` exited 0 with `All checks passed!`. The existing browser scripts were not rerun for this assertion-only research change; the previously tested renderer and report content were unchanged.
