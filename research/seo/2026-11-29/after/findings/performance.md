# Performance re-audit - controlled full-font WOFF2 comparison

Date:2026-11-29. This report compares the corrected design with an otherwise identical full-font WOFF2 candidate. It does not conflate the site's design corrections or later metadata changes with the font experiment. Source application and independent geometry verification are tracked separately.

## Method and limits

A reproducible **controlled local diagnostic**, not Lighthouse, PSI or field CWV. The control uses the immutable pre-SEO 14-page HTML build and assets, with only the root owner's corrected stylesheet (SHA-256 `950068e37bf75219f7566b712d34c2abf720afb9557e691d2f2feee5f779c525`) substituted. The comparison copy changes only that CSS font data URI and its provenance comment. Its HTML, content, design rules, and other assets are byte identical. This isolates the font experiment from the earlier design corrections and later SEO metadata changes.

Five fresh contexts in one Chromium 158.0.8127.18 process per device/page; home and reference represent authored and generated page templates (20 navigations per batch). Local loopback server, precomputed gzip level 6, cache disabled, external requests blocked, sandbox explicitly enabled and `--no-sandbox` rejected. Desktop:1440x1000, DPR1,40ms latency,10Mbit/s download, native CPU. Mobile:390x844,DPR3,150ms latency,1.6Mbit/s download,4x CPU slowdown. LCP and largest-session-window CLS are browser PerformanceObserver entries collected through font readiness plus one second; FCP/TTFB/load are browser diagnostics. Load-phase CLS is not whole-session CLS. Batches are sequential on a shared workstation, so timing differences are descriptive and cannot establish a causal speedup, field improvement, or ranking benefit. Native compression implementations can differ; all encoded-size comparisons here use this same Node zlib implementation.

No representative interaction session was performed: **INP unknown**. No authenticated CrUX/Search Console or traffic data was supplied: **field LCP/INP/CLS and a CWV verdict unknown**. Lighthouse performance score is `null`, not fabricated. A fast final template is not proof of every page/user/network combination.

## After measurements

|Device / page|LCP median ms (min-max)|Load-phase CLS median (min-max)|
|---|---:|---:|
|desktop / index.html|576 (520-1244)|0.0397 (0.0000-0.0397)|
|desktop / reference.html|332 (316-392)|0.1648 (0.1648-0.1648)|
|mobile / index.html|2412 (1956-3048)|0.0000 (0.0000-0.0000)|
|mobile / reference.html|1480 (1396-1868)|0.0000 (0.0000-0.0000)|

All 20 candidate navigations succeeded; font readiness passed 20/20; runtime/browser errors 0. Deterministic savings:TTF 193,056 to WOFF2 83,980 binary bytes (56.50% smaller). CSS 290,924 to 145,737 raw bytes (49.91% smaller), and 145,452 to 94,032 gzip6 bytes (35.35% smaller). No request to a font CDN was added. The full upstream license is retained.

|Device / page|Before LCP median ms|After LCP median ms|Before / after CLS median|
|---|---:|---:|---:|
|desktop / index.html|584|576|0.0397 / 0.0397|
|desktop / reference.html|384|332|0.1648 / 0.1648|
|mobile / index.html|2780|2412|0.0000 / 0.0000|
|mobile / reference.html|1736|1480|0.0000 / 0.0000|

The medians are descriptive under the recorded model; timing ranges overlap. They support keeping the smaller asset, not a claim of production speed or SEO gains. Local median target checks changed from LCP 3/4 to 4/4 and load-phase CLS 3/4 to 3/4 across the four device/page combinations. These are explicit audit observations, not a Lighthouse score or field CWV pass.

## Font identity and design safeguards

FontTools 4.66.1 and Brotli 1.2.0 were installed only in `.verification/seo/font-venv`. Conversion used the exact official TTF SHA-256 `966c5c29b4755da84b6854d5c21dd4eaa2420225d0e9874de602de176d4a9f31`, without subsetting. WOFF2 SHA-256:`cb4d777c1b146887a2902ef01ba91cb3fb0c85e9804e95794eb289a1966c0782`.

The deterministic conversion check proves all 876 glyph coordinates, contour endpoints, flags, drawing operations and hint instructions equal, identical glyph order, 780 best-cmap entries and identical XML semantics for 17 tables including gvar/HVAR/MVAR/fvar and GDEF/GPOS/GSUB. Font names and axes are preserved. `head` geometry/time/revision properties match; WOFF2 sets its defined lossless-transform flag bit 11 and container checksum/offsets can differ. Details:`.verification/seo/font-conversion-verification.json` and reproducible generator`font-candidate.py`. Independent all14-page browser geometry/pixel checks are in the separate font parity report.

## Remaining finding and outside-code checks

**Medium - reference desktop CLS remains 0.1648 in 5/5 matched candidate runs.** The font-only compression did not fix it. The final steady-state font/layout is expected to remain identical; changing fallback metrics or font-loading behavior would be a separate design-sensitive follow-up, requiring its own review and matched re-test. Do not call this project field-CWV healthy from these results.

After publication, obtain page-level CrUX/Search Console evidence if traffic is sufficient, separated by device; insufficient field data stays unknown. Recheck the production encoded response/caching behavior on GitHub Pages because the local server is only a model. No analytics script, telemetry, indexing submission, traffic/ranking claim or representative INP measurement was introduced.

Raw samples:`.verification/seo/performance-after-font.json`; command:`node .verification/seo/performance-lab.cjs .verification/seo/performance-font-candidate .verification/seo/performance-after-font.json 5`.

## Current primary references

Consulted 2026-11-29: [Google Search Central CWV guidance](https://developers.google.com/search/docs/appearance/core-web-vitals), [Google web.dev metric thresholds](https://web.dev/articles/defining-core-web-vitals-thresholds), and [Google web.dev font guidance](https://web.dev/articles/font-best-practices). Good field targets are LCP <=2,500 ms, INP <=200 ms, CLS <=0.1, evaluated at the 75th percentile of real visits per metric and separately by device. The local medians below are diagnostic context only.
