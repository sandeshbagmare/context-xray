# Performance baseline - corrected design, before SEO font optimization

Date:2026-11-29. Site type:open-source developer CLI/software documentation. Baseline state is immutable `.verification/seo/performance-design-baseline`, bound by `performance-design-baseline-manifest.json`. The earlier defective design snapshot is retained separately and is not the before state for this comparison.

## Method and limits

A reproducible **controlled local diagnostic**, not Lighthouse, PSI or field CWV. The control uses the immutable pre-SEO 14-page HTML build and assets, with only the root owner's corrected stylesheet (SHA-256 `950068e37bf75219f7566b712d34c2abf720afb9557e691d2f2feee5f779c525`) substituted. The comparison copy changes only that CSS font data URI and its provenance comment. Its HTML, content, design rules, and other assets are byte identical. This isolates the font experiment from the earlier design corrections and later SEO metadata changes.

Five fresh contexts in one Chromium 158.0.8127.18 process per device/page; home and reference represent authored and generated page templates (20 navigations per batch). Local loopback server, precomputed gzip level 6, cache disabled, external requests blocked, sandbox explicitly enabled and `--no-sandbox` rejected. Desktop:1440x1000, DPR1,40ms latency,10Mbit/s download, native CPU. Mobile:390x844,DPR3,150ms latency,1.6Mbit/s download,4x CPU slowdown. LCP and largest-session-window CLS are browser PerformanceObserver entries collected through font readiness plus one second; FCP/TTFB/load are browser diagnostics. Load-phase CLS is not whole-session CLS. Batches are sequential on a shared workstation, so timing differences are descriptive and cannot establish a causal speedup, field improvement, or ranking benefit. Native compression implementations can differ; all encoded-size comparisons here use this same Node zlib implementation.

No representative interaction session was performed: **INP unknown**. No authenticated CrUX/Search Console or traffic data was supplied: **field LCP/INP/CLS and a CWV verdict unknown**. Lighthouse performance score is `null`, not fabricated. A fast final template is not proof of every page/user/network combination.

## Observed baseline

|Device / page|LCP median ms (min-max)|Load-phase CLS median (min-max)|
|---|---:|---:|
|desktop / index.html|584 (500-1268)|0.0397 (0.0000-0.0397)|
|desktop / reference.html|384 (368-416)|0.1648 (0.1648-0.1648)|
|mobile / index.html|2780 (2300-4248)|0.0000 (0.0000-0.0000)|
|mobile / reference.html|1736 (1692-1864)|0.0000 (0.0000-0.0000)|

All 20 navigations succeeded; font readiness passed 20/20; runtime/browser errors 0. Baseline CSS:290,924 raw bytes,145,452 gzip6 bytes. It embeds the unchanged official Onest variable TTF: 193,056 binary bytes, 876 glyphs, 780 best-cmap entries. No executable JavaScript exists in these two control HTML inputs.

**Medium - oversized render-blocking stylesheet:** full TTF base64 accounts for most CSS bytes. Test lossless full-font WOFF2 container compression. Preserve every glyph, variable/shaping table, complete OFL, design rule and font loading behavior. Dependency:root CSS freeze (complete before measurement). Failure check:any font semantic/geometry/pixel difference or failed font load rejects candidate. Leading indicator:built CSS raw/encoded byte size.

**Medium - desktop reference load-phase instability:** reference CLS 0.1648 in 5/5 local baseline samples exceeds 0.1 as diagnostic context. Shift attribution includes paragraphs, H2 and a table wrapper changing width/vertical position around first render; font swap is a plausible explanation, not proved solely by this trace. Compression alone must be rechecked. Failure check:repeatable desktop reference CLS remains above 0.1 in the matched local test. Leading indicator:reference CLS with shift attribution and font state; verify in actual field data when sufficient data exists. No broad styling/loading-behavior change is part of the authorized font-only patch.

Raw samples and exact browser arguments:`.verification/seo/performance-before.json`; reproducible runner:`.verification/seo/performance-lab.cjs`. Commands:`node .verification/seo/performance-lab.cjs .verification/seo/performance-design-baseline .verification/seo/performance-before.json 5`.

## Current primary references

Consulted 2026-11-29: [Google Search Central CWV guidance](https://developers.google.com/search/docs/appearance/core-web-vitals), [Google web.dev metric thresholds](https://web.dev/articles/defining-core-web-vitals-thresholds), and [Google web.dev font guidance](https://web.dev/articles/font-best-practices). Good field targets are LCP <=2,500 ms, INP <=200 ms, CLS <=0.1, evaluated at the 75th percentile of real visits per metric and separately by device. The local medians below are diagnostic context only.
