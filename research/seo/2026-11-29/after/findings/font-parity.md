# Independent full-font parity review

Result: **PASS in the tested Chromium environment.** The full Onest WOFF2 candidate preserves the fixed-design control's rendered content and geometry across all 14 pages at desktop and mobile sizes. This review makes no load-time, field Core Web Vitals, search ranking, or indexing claim.

## Inputs and scope

- Control: `.verification/seo/performance-design-baseline`, derived from the immutable pre-SEO HTML build with only the separately approved design-fix stylesheet substituted.
- Candidate: `.verification/seo/performance-font-candidate`.
- Both builds contain the same 17 files. All 16 files other than `style.css`, including all 14 HTML pages, are byte identical.
- Control CSS: 290,924 bytes, SHA-256 `950068e37bf75219f7566b712d34c2abf720afb9557e691d2f2feee5f779c525`.
- Candidate CSS: 145,737 bytes, SHA-256 `45b810071f938b85b42f599b169997d23a65b262bb6c452ed244e6fe98385606`.
- An independent byte-level transformation check confirmed that the stylesheet differs only in the embedded font data URI, its format declaration, and the font provenance comment. The design-fix rules are preserved.

## Independent font checks

The original embedded font matches the official source TTF with SHA-256 `966c5c29b4755da84b6854d5c21dd4eaa2420225d0e9874de602de176d4a9f31`. The candidate's embedded bytes match the generated WOFF2 with SHA-256 `cb4d777c1b146887a2902ef01ba91cb3fb0c85e9804e95794eb289a1966c0782`.

Independent parsing confirmed equal glyph order, the complete 780-entry best character map, all 876 glyphs' coordinates, contour endpoints, flags, default drawings and hint instructions, and 17 other tables' complete XML semantics. The equal tables include full character maps, horizontal metrics, `GDEF`, `GPOS`, `GSUB`, `HVAR`, `MVAR`, `STAT`, `fvar` and `gvar`, preserving the variable-weight and shaping data. The only `head.flags` difference is WOFF2's lossless-transform bit 11; container checksums and offset representation are excluded from semantic equality.

The complete upstream OFL text remains present in both stylesheets. The upstream file uses LF line endings while the pre-existing stylesheet copy uses CRLF; the candidate preserves the existing license copy. Therefore “complete license text preserved” is accurate; “byte identical to the upstream license file” would be inaccurate.

## Browser checks

Execution completed on 2026-11-29 from 10:58:35 to 10:59:22 UTC using Chromium `158.0.8127.18` and Playwright's existing installation. The browser sandbox was explicitly enabled, `--no-sandbox` was absent, service workers were blocked, and any external HTTP resource request would have been blocked and reported.

The test made 56 independent navigations: control and candidate for each of 14 pages at 1440×1000 desktop (DPR 1) and 390×844 mobile (DPR 3). It awaited complete font loading and three animation frames. Reduced motion was enabled consistently for deterministic parity comparison.

All **28/28 page-device pairs passed**. All captured state hashes were exactly equal; the configured 0.000001 CSS-pixel numerical tolerance was not needed. The comparisons cover:

- Full visible body text and every link's authored URL, text and relevant attributes.
- 3,522 visible element records, including bounds, scroll sizes and computed typography.
- 3,118 visible text-node records, including every returned line rectangle.
- 1,008 canvas font-metric records: weights 100 through 900 over four strings containing text, numerals, punctuation, ligatures and Cyrillic examples.
- Successful Onest load and equal variable-font face status.

There were **zero runtime errors, zero failed HTTP responses and zero external runtime requests**. Home-page viewport PNGs were byte identical in both device configurations, which also proves identical pixel data for those captures:

| Capture | Control and candidate PNG SHA-256 |
|---|---|
| Desktop | `64c18b10c96f3576513574b7b8bae7a514fda4c5a9055ff955b53c6e2d5c1581` |
| Mobile | `d5dc0f7ba580c4d789a617cf5060fda60e9973ea55018262f3fd2fd60b946764` |

## Reproduction and evidence

Run `node .verification/seo/font-layout-parity.cjs` with the two input snapshots present. It writes `.verification/seo/font-layout-parity.json`, complete captured states in `font-layout-parity.snapshots.jsonl`, and paired home-page PNGs under `font-layout-parity/`. The executed script's SHA-256 is `3dfe0ec29a45c7e74044f2d30c7a3bf0c342e50f9472497486eaa3a61a2323fb`. Independent font and CSS-scope results are in `.verification/seo/font-layout-parity.scope.json`; the conversion owner's separate proof is `.verification/seo/font-conversion-verification.json`.

Limits: this establishes parity for the stated Chromium build, pages, viewport sizes, current visible/default disclosure states and font data. It is not a cross-browser or assistive-technology certification. The full-font semantic checks support unchanged unshown glyph/variation data; the screenshots themselves cover only the home-page viewport. Deployment and final assembled-site checks remain the coordinator's separate responsibility. This reviewer changed no product source or approval manifest.
