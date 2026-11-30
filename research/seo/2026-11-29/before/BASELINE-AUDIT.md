# Frozen SEO baseline — November 29, 2026

## Scope

This baseline is the immutable redesigned, **pre-SEO** 14-page site in `.verification/brand-site-20261129`. Its 17-file hash inventory is `.verification/brand-qa/baseline-site-manifest.json`. The publicly deployed site at `https://sandeshbagmare.github.io/context-xray/` is an older version; live HTTP, TLS, robots and external-tool observations are labeled separately in the specialist reports. The baseline is not a measurement of the later CSS corrections or SEO build.

The site is an open-source developer CLI and documentation site. It is not assumed to be a paid SaaS, local business, publisher or ecommerce storefront. The product brief and evidence limitations govern every proposed change.

## Baseline observations

| Direct observation | Before | Evidence |
|---|---:|---|
| Public HTML pages | 14 | `technical-data.json` |
| Unique title elements | 14/14 | `technical-data.json` |
| Exactly one H1, language and viewport | 14/14 each | `technical-data.json` |
| Heading-level gaps, duplicate IDs | 0, 0 | `technical-data.json` |
| Pages reachable from home within one link | 14/14 | `findings/sitemap.md` |
| Orphans / broken local targets or fragments | 0 / 0 | `findings/sitemap.md` |
| Description metadata | 1/14 | `technical-data.json` |
| Canonical URL declarations | 0/14 | `technical-data.json` |
| Open Graph and Twitter-card metadata | 0/14 | `technical-data.json` |
| JSON-LD pages / malformed blocks | 0/14 / 0 existing blocks | `findings/schema-counts.json` |
| Nonempty main text without executable JavaScript | 14/14 | `findings/geo.md` |
| Sitemap / project robots artifact / llms map | absent / absent / absent | `technical-data.json` |
| Image elements needing alternative text | 0 images; not applicable | `findings/images.md` |
| Decorative inline SVGs hidden from assistive semantics | 16/16 | `findings/visual-counts.json` |
| Generated table scrollports skipped in normal Tab order | 6 | `findings/visual.md` |

No critical indexing blocker, broken crawl graph, heading defect, missing image alt text or malformed existing structured data was established. Missing metadata and discovery files are optimization opportunities; they are not evidence that Google failed to index the site.

## Priorities frozen before implementation

1. **Medium — page identity and snippets.** Add accurate titles where filename-like labels underdescribe purpose, unique descriptions, absolute project-path canonicals and consistent social metadata for all 14 existing pages. Keep public strings in reviewed `docs/seo.json`. Dependencies: exact canonical inventory. Failure check: any missing/duplicate metadata, wrong project path, unsupported claim or changed visible body copy. Leading indicator: deterministic all-page metadata checks.
2. **Medium — deterministic discovery.** Publish one XML sitemap containing the exact 14 canonical HTML URLs. Omit invented modification dates, frequencies and priorities. Dependency: metadata URL inventory. Failure check: XML parse failure, extra/missing URL or canonical disagreement. Leading indicator: equal sitemap/canonical URL sets.
3. **Medium — truthful structured data.** Describe existing pages with `WebPage` and their `WebSite`; describe the homepage's linked Python/MIT repository with `SoftwareSourceCode`. Dependency: reviewed metadata. Failure check: unparsable JSON, unsafe script escaping, wrong identities or fabricated offers, ratings, people, organizations or dates. Leading indicator: all-page local graph validation. This is semantic markup, not a Google rich-result or site-name eligibility claim.
4. **Medium — keyboard access.** Make generated table scrollports focusable labeled regions. Preserve wording and table structure. Failure check: normal Tab navigation still skips a scrollable table or a new label is inaccurate. Leading indicator: focused browser and renderer tests.
5. **Medium — measured asset cost.** Measure the corrected-design CSS/font control before considering lossless full-glyph WOFF2 compression. Root-owned preexisting visual fixes are a separate design batch. Failure check: altered glyphs/metrics, layout regression, failed font load or no meaningful transfer reduction. Leading indicator: exact asset bytes and matched browser lab measurements. Field Core Web Vitals remain unknown.
6. **Low — supplementary machine map and sharing card.** Publish an accurate optional `llms.txt` inventory and a deterministic brand typography social image with source/font/license provenance. Dependency: canonical URLs and final asset bytes. Failure check: broken links, unsupported claim or missing provenance. No AI citation or ranking gain is assumed.

## Outside-repository actions and unavailable evidence

Origin `https://sandeshbagmare.github.io/robots.txt` returned 404; no origin rules were observed. A file under `/context-xray/robots.txt` does **not** control that origin's crawler policy. An explicit policy or origin sitemap declaration requires the account-root Pages repository or an owner-controlled custom domain. There is no observed robots block requiring a new allow rule.

Authenticated Search Console inspection, analytics, production bot logs, field CrUX and platform citation measurement were unavailable. The anonymous PageSpeed/Agentic requests were quota-limited; a failed tool call is not a zero or a pass. Common Crawl's bounded host/domain lookup cannot prove project-level backlink absence; backlink health remains insufficient data, 0/7 factors scored. Google/Matomo credentials were not configured, and no drift baseline existed. No paid API, submission, outreach or external account change was performed.

After approved publication, the owner can verify the appropriate Search Console property, submit the project sitemap, inspect representative URLs and review current AI inclusion/reporting controls using actual account access. A separate editorial opportunity is to give first-time visitors a direct source-acquisition step in the installation guide; current instructions assume an existing checkout. This audit does not silently change that body copy.

## Method, synthesis and limits

The pinned Claude SEO 2.6.3 audit workflow supplied ten parallel roles: technical, content, schema, sitemap, performance, visual, GEO, agentic, backlinks and SXO. Current primary platform documentation was checked where policy affects the work; speculative bundled statistics were excluded. Specialists distinguish live older deployment checks, frozen HTML parsing, actual browser checks, reused attributed QA and unavailable measurements.

The synthesis follows PERCEIVE (read existing product and actual evidence), ANALYZE (identity/discovery and keyboard gaps), VALIDATE (retain content/design/facts, reject inapplicable app-review/local/commerce tactics), ACT (implement the bounded artifacts and repeat the same checks). Each action above has its dependency, failure test and leading indicator. No word-count padding, keyword stuffing, special AI schema, fake review, artificial backlink campaign or generic content rewrite is recommended.

The requested category weights are Technical 22%, Content 23%, On-page 20%, Schema 10%, Performance 10%, AI readiness 10%, Images 5%. The final comparison will expose its exact observable-component numerators, denominators and applicability; unavailable field outcomes and a zero-image denominator must not be converted into invented scores. Any computed index is an audit-specific implementation checklist, **not** an official service score, search ranking, E-E-A-T certification or predicted citation rate.

The matched re-audit must inspect the final frozen 14-page build, verify public metadata/discovery consistency, recheck keyboard access and asset provenance, and explicitly keep actual indexing, traffic, field performance, authority and AI citations unknown until real evidence is available.
