# Structured-data baseline - 2026-11-29

## Scope and method

This is the immutable redesigned **pre-SEO** build at `.verification/brand-site-20261129`, containing 14 HTML documents. It is not the older live Pages deployment. Every file was parsed offline with Python's standard-library HTMLParser: exact JSON-LD MIME type, Microdata attributes, and RDFa attributes were inventoried. JSON-LD bodies would be parsed with `json.loads`; no existing bodies were present. This scan uses source HTML; it does not claim a Google render, schema-validator submission, indexing inspection or rich-result test. No browser, network fetch of the local build, or SSRF override was required.

Guidance read: the pinned `seo-schema` skill, agent, and `skills/seo/references/schema-types.md` from AgriciDaniel/claude-seo commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098` (v2.6.3). Skill model hints were not used to choose an agent override.

## Detection and validation

| Measure | Baseline |
|---|---:|
| HTML pages inspected | 14 |
| Pages with JSON-LD | 0/14 |
| JSON-LD blocks | 0 |
| Invalid JSON-LD blocks | 0 (no blocks exist) |
| Pages with Microdata | 0/14 |
| Pages with RDFa | 0/14 |
| Pages with exactly one H1 | 14/14 |

`schema-counts.json` records every page path and SHA-256; `.verification/seo/schema-baseline.json` includes titles, H1s and detected metadata. Absence is a modest semantic-description opportunity, not a broken-schema error or evidence that indexing is blocked.

## Findings and bounded recommendation

**S1 - Medium: there is no explicit page/site/source-code graph.** The visible material identifies a local Python CLI, an offline review workbook, optional phase skills, and a linked public source repository. Add one initial-HTML JSON-LD block with truthful `WebSite` and `WebPage` nodes, and a homepage `SoftwareSourceCode` node. The source-code type describes computer-programming source and supports `codeRepository` and `programmingLanguage`; `isPartOf` can relate a page to its site. This is a semantic interpretation of the site's visible subject, not a promised search feature. [SoftwareSourceCode](https://schema.org/SoftwareSourceCode), [WebPage](https://schema.org/WebPage), [WebSite](https://schema.org/WebSite), [isPartOf](https://schema.org/isPartOf).

First principle: machine-readable facts should describe the same entity and page a reader can inspect. Dependency: approved per-page canonical URLs, titles and descriptions must exist first; serialize from that reviewed metadata source, not a separate unreviewed claim map. Use the project base `https://sandeshbagmare.github.io/context-xray/`, not the origin root, for identities. On each documentation page use its canonical URL, page-specific name/description, and `isPartOf` the same site ID. The homepage may connect `about` to its source-code node. `proposed-homepage-schema.json` demonstrates the small graph using existing facts.

How to know it failed: any page has unparsable JSON, missing document `@context`, an entity without `@type`, a relative/wrong-project URL, a duplicated/conflicting page identity, an unsupported claim, or metadata that disagrees with the visible topic. Add deterministic build tests for these properties, including escaping `<`, `>`, `&` and closing-script input so JSON serialization cannot terminate its HTML script. Monitor the build tests on every documentation change.

**S2 - Info: Google site-name eligibility is constrained by this host path.** Google's site-name feature supports a domain or subdomain, not a subdirectory. `WebSite` on this `/context-xray/` project path may still describe the related pages; it must not be reported as creating a separately eligible Google site name. A custom-domain or root-site decision is outside this code change. [Google site-name technical guidelines](https://developers.google.com/search/docs/appearance/site-names).

**S3 - Info: do not manufacture software-app rich-result prerequisites.** Google's software-app feature requires an app name, an offer price, and a rating or review. No authentic public user-rating/review evidence was found in this audit scope. `SoftwareSourceCode` is the narrow recommendation here; adding `SoftwareApplication` without its feature prerequisites does not establish eligibility, and inventing a rating or price claim is unacceptable. [Google software-app structured-data requirements](https://developers.google.com/search/docs/appearance/structured-data/software-app).

## Claim provenance and exclusions

| Candidate field | Local evidence | Decision |
|---|---|---|
| `name` | Existing visible brand / page titles | Use exact reviewed brand/page title |
| `url`, `@id` | Requested live GitHub Pages project URL and built page paths | Absolute HTTPS project URLs |
| `description` | Approved visible content / reviewed metadata | Page-specific accurate summary; no new savings claim |
| `codeRepository` | Existing homepage GitHub source links | Use public repository URL |
| `programmingLanguage` | `docs/installation.md`, `pyproject.toml` | Python |
| `license` | `LICENSE`, `pyproject.toml` | URL of the actual MIT license document |
| person / organization / employer / contact | No verified identity scope supplied for schema | Omit |
| offers / rating / reviews | No verified rating/review evidence | Omit |
| release or publication / modification dates | Build time is not evidence of all page publication dates | Omit |
| FAQ / HowTo / Article | These pages are product/docs, not genuine community Q&A or dated articles | Do not add for a claimed rich result |

Google recommends JSON-LD, requires structured data to represent visible page content, and does not guarantee a search-result display even for correctly marked-up pages. The planned graph is not a prediction of rankings, indexing, Google AI Overview selection, ChatGPT citations, Perplexity citations or traffic. [Google general structured-data guidelines](https://developers.google.com/search/docs/appearance/structured-data/sd-policies).

## Re-audit contract

Repeat the same 14-page scan on the coordinator's frozen final build. Validate every JSON-LD block as JSON; check supported graph types and property shapes, absolute URLs, canonical/page-name agreement, shared site identity, and absence of invented identities/offers/ratings/dates. Report JSON syntax and these local semantic checks separately from Google Rich Results Test, Google site-name eligibility and actual indexing. Those external service outcomes remain unmeasured until explicitly tested with appropriate access.

Primary web sources were opened on 2026-11-29. The first search attempt returned an upstream concurrency-limit 429; direct official-page opens then succeeded. No paid API or external submission was made.
