# Visual and mobile baseline - 2026-11-29

Scope: 14 static HTML pages in the immutable redesigned pre-SEO build `.verification/brand-site-20261129`. This is an open-source developer CLI/documentation site. It is not the older currently deployed Pages site. Source files and CSS were not changed by this specialist.

## Method and evidence

- Fresh offline HTML census: `.verification/seo/visual/before-census.json`; Python standard-library HTMLParser; all 14 HTML inputs have SHA-256 fingerprints in that file.
- Independent browser QA reused with attribution: `.verification/brand-qa/baseline-handoff.json` and `.verification/brand-qa/baseline-browser-structure.json`, authored by the brand source/constraints QA agent. It covers 14 pages at four widths (56 page/viewport layouts), 221 local reference candidates/38 distinct URLs, native disclosure keyboard behavior, font readiness, runtime requests and errors.
- SEO visual specialist independently opened and visually inspected the preserved 1440x1000, 390x844 and 320x844 viewport PNGs. The handoff also contains 1280x900 and full-page captures, their dimensions and hashes. Captures are under `.verification/brand-qa/baseline-captures/`; they are ignored raw evidence, not shipped assets.
- This reuses existing controlled local rendering; it does not claim that the claude-seo screenshot renderer fetched localhost (its SSRF protections were not bypassed). No browser security settings were changed by this specialist. The SEO skill's example 1920x1080/375x812 viewports were not separately captured in this baseline; the observed widths are reported exactly.
- This is a focused visual/semantic audit, not a WCAG conformance certificate, a field-CWV measurement, or a ranking prediction. CSS repairs below are pre-existing design corrections and must not be represented as SEO-only performance gains.

## Observations and denominators

| Check | Result |
|---|---:|
| HTML pages examined | 14 |
| Exactly one H1 | 14/14 |
| Exactly one main landmark | 14/14 |
| Skip-to-content link present | 14/14 |
| Heading increases that skip a level | 0 |
| Duplicate IDs | 0 |
| Named navigation landmarks | 14/14 |
| Inline SVG icons hidden by self or ancestor | 16/16 |
| Runtime external requests, console errors, page errors (independent QA) | 0, 0, 0 |
| Page/viewport layouts in reused browser QA | 56 |
| Table scroll containers | 10 |
| Containers with explicit tabindex=0 in source | 2/10 |
| Containers verified skipped in normal Tab order at small widths | 6/10 |

The remaining two generated containers contain focusable links and were reached in the tested Chromium behavior; do not inflate the six confirmed failures into eight. Absence of an explicit tabindex alone is not the measured failure count. The authored homepage's two labeled regions already have tabindex=0.

The main H1 and primary audit CTA are visible in the independently opened 1440, 390 and 320 pixel wide first-viewport captures. Navigation remains visible and wraps at mobile widths. The project identity, local CLI boundary and product limitation link are readable. All text, comparison counts and captions are native HTML; no screenshot contains the only copy of a product claim.

## Prioritized findings

### V-01 - High: oversized decorative SVGs create layout overflow (design baseline)

Evidence: `index.html` `.change-receipt svg` and `.fixture-count svg`; screenshot `desktop.png` shows a giant checkmark extending beyond the comparison card. The preserved 390-wide full-page capture is 531 pixels wide, and independent browser QA reports after-values extending to x531 at 390 and x461 at 320. The visual icon semantics are already decorative; this is a sizing defect, not missing alternative text.

Observation: the icons take excessive layout space and push the numerical explanation beyond the mobile viewport. Recommendation: the root-owned CSS repair should bound these SVG dimensions and preserve the real textual counts/caveats. Dependency: complete the pending root design fix before taking the pure SEO performance baseline. Failure check: at 320/390 widths document scrollWidth must not exceed clientWidth, and the complete counts/captions must remain visible. Leading indicator: horizontal scroll and clipped fixture metrics on the narrowest supported viewport.

### V-02 - Medium: label run-in and narrow feature headings (design baseline)

Evidence: `desktop.png` renders `Duplicate paragraphPreserve...` without a visual separation; full baseline QA identifies `.feature-line` flex squeezing headings into thin columns. Recommendation: root CSS owner separates the duplicate label and allows feature headings a readable width without changing the words. Failure check: no overlapping/run-in text; feature headings remain legible at all four QA widths. Dependency: same bounded CSS batch as V-01. Leading indicator: screenshot review of the duplicate annotation and feature section after stylesheet edits.

### V-03 - Medium: six generated table scrollports are skipped in keyboard Tab navigation

Evidence: browser keyboard checks at 390/320 widths: `techniques.html` table 0; `reference.html` tables 0-3; `environments/index.html` table 0. Source wrappers are `<div class=table-wrap>`; the browser report records tabIndex -1, sequential=false. Programmatic focus and arrow scrolling work, but that does not make them reachable in normal Tab navigation.

Recommendation: renderer owner adds native keyboard focusability and a meaningful region label to generated overflow table wrappers, with a focused renderer regression test. Keep native tables and all cell content. Dependency: renderer change requires the normal independent public-source review/build checks. Failure check: Tab reaches each overflowing region and arrow keys scroll it at mobile widths without introducing a keyboard trap. Leading indicator: automated sequential-focus check on newly added Markdown tables.

### V-04 - Informational: first-viewport mechanism visibility falls below the design contract

Evidence: the existing first-viewport design gate measured the comparison figure's visible fraction as 0.46 at 1440x1000 and 0.11 at 390x844 against the design workflow's 0.50 threshold. This is a local design acceptance criterion, not a Google ranking threshold. Recommendation: let the root design owner assess this after V-01/V-02; report the final value as a design result. Failure check: re-run the same design gate with the same viewports after the CSS batch. Leading indicator: preserved first-viewport capture and geometry report.

## Limits

No field usability telemetry, actual touch-user testing, assistive-technology session or mobile Google indexing data was available. Contrast, every touch-target dimension, and all possible viewport widths were not certified here. The existing font and content inventory were preserved. A final build re-audit will use the same census and browser checks and distinguish root design corrections from SEO metadata changes.
