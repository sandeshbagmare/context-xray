# Content baseline audit

Date: 2026-11-29. Specialist: `seo_content`. Status: complete offline content baseline.

## Scope, guidance, and measurement boundary

The subject is an open-source local Python CLI, offline review workbook, and developer documentation site. The immutable source for this assessment is `.verification/brand-site-20261129/`, containing fourteen HTML pages. It is the redesigned, pre-SEO build; the older live deployment is not this content baseline. Repository `AGENTS.md` and `PRODUCT.md` were read. The pinned `AgriciDaniel/claude-seo` 2.6.3 content skill, content agent, quality gates, E-E-A-T framework, and scoring guide were read at commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`.

The census combines direct offline inspection of each HTML `main` with the existing trafilatura boilerplate-stripped extraction in `.verification/seo/geo-before.json`. The reproducible census is `.verification/seo/content_audit.cjs`; raw counts, fourteen text inputs, fourteen canonical-launcher `content_quality.py` outputs, and the site-wide `metadata_template.py` result are in `.verification/seo/content-before/`. The durable structured result is [content-counts.json](content-counts.json). This audit made no source, content, CSS, installation, setup, or publication changes.

Google's current helpful-content guidance was checked on 2026-11-29; the fetched page reports last update 2026-10-05. Its Who/How/Why questions support accurate authorship and process disclosure where expected. It explicitly rejects padding to a preferred word count and explains that E-E-A-T is not itself a specific ranking factor. Accordingly, no numeric semantic quality, authority, E-E-A-T, or AI citation score is invented here. The installed skill's numeric model is an internal heuristic, not an observed platform score. [Google Search Central: creating helpful, reliable, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content).

## Repeatable objective observations

| Check | Observed count | Interpretation |
|---|---:|---|
| Nonempty extracted main content | 14/14 pages | No missing-main-text page in the frozen scope. |
| Distinct exact main-text digests | 14/14 pages | No wholly duplicated page text; not a semantic originality proof. |
| Main text carries the current audit date | 14/14 pages | Date presence only; does not verify ongoing source currency. |
| Main links to the evidence registry | 14/14 pages | A direct route to dated claims and qualifications. |
| Exactly one H1; no skipped heading levels | 14/14; 0/14 skips | Existing main heading structure is coherent. |
| External sources linked in main text | 13/14 pages | The remaining environment chooser links internally to all six guides; not a citation defect. |
| Pages containing tables / code examples | 6/14; 10/14 | Comparisons and commands are available as text. |
| Exact repeated paragraphs of at least 15 words across pages | 0 | A narrow duplication check; common subjects and short labels remain appropriate. |
| Nonempty descriptions / unique titles | 1/14; 14/14 | Thirteen descriptions are absent; title uniqueness alone does not make them descriptive. |
| Generic main anchors exactly 'click here', 'here', or 'read more' | 0 | Destination labels generally identify a task or source. |

Words below are Unicode alphanumeric runs, allowing internal apostrophes/hyphens, in the supplied trafilatura text. They are an inspection aid, not a ranking threshold. The total is 11,911 words; the page range is 306–2,335. No page is below the skill's 100-word missing-content triage boundary. Documentation and navigation pages are assessed against their actual purpose; service, blog, local-business, and commerce word-count floors do not apply.

| Page | Extracted words | Longest main paragraph, words |
|---|---:|---:|
| `analyzers.html` | 1427 | 126 |
| `environments/claude-code.html` | 456 | 63 |
| `environments/codex.html` | 483 | 82 |
| `environments/copilot.html` | 388 | 50 |
| `environments/cursor.html` | 354 | 59 |
| `environments/generic.html` | 321 | 55 |
| `environments/index.html` | 306 | 50 |
| `environments/opencode.html` | 348 | 61 |
| `index.html` | 1869 | 70 |
| `installation.html` | 769 | 81 |
| `limitations.html` | 740 | 96 |
| `reference.html` | 2335 | 86 |
| `techniques.html` | 1181 | 79 |
| `updating.html` | 934 | 105 |

The pinned content detector ran through the canonical installed launcher on all fourteen extracted text files. All fourteen returned success at its default 60 threshold; no input had a filler-phrase match, AI-pattern phrase match, or repetitive flag. These do not establish human authorship or semantic accuracy. Eight pages received its capitalization/entity-based `low-density` flag. The environment chooser received `thin-content` because its detector tokenizer counted 299 tokens, one below its generic 300-token boundary; the separate documented census counts 306 words. Manual inspection finds a specific six-host comparison, limits, and onward routes. Neither heuristic justifies padding or new claims. Raw detector composites are retained without presenting them as SEO quality scores.

The metadata detector checked 14 pairs: `site_risk=low`, `templated_ratio=0.0`, `templated_count=0`, and no shared CTA phrases. Thirteen empty descriptions are separately recorded. A low templating-risk result does not clear missing metadata.

## Who, How, Why and evidence

**Who:** the site consistently identifies Context X-Ray Audit and links to its public source, but the frozen main pages do not contain an explicit maintainer bio or authored-by statement. This is an owner-supplied identity opportunity, not grounds to invent a person, organization, credentials, physical address, testimonials, or ratings. External recognition and reputation were not measured by this content audit.

**How:** the site provides commands, methods, registries, source dates, confidence scopes, synthetic fixture disclosures, and failed/zero results. The homepage explicitly says subagents performed the public-repository reviews and that actual provider usage, overhead, billing, and task quality are unmeasured. The source catalogue distinguishes documented interfaces from execution tests and endorsements. These are observed process disclosures, not proof of broad production accuracy.

**Why:** the homepage explains the inspect→review→select workflow, the installation guide gives explicit local execution commands, environment pages separate shipped imports from researched host surfaces, and the limitations page answers what an audit can and cannot establish. The scope is consistent across the inspected set. No task needs a sales-pricing page, paid-SaaS persona, or local-business trust block.

An independent child agent checked six requested homepage evidence groups against repository artifacts. No discrepancies were found in that scope: (1) synthetic 335→264 counted UTF-8 bytes and 84→67 estimated units, with remaining contradiction/stale-reference findings; (2) 34 held-out synthetic cases and recall fractions 6/7, 2/4, 1/1, 1/1, 2/2, 0/2; (3) the four completed public inventories sum to 84 candidates, 672,095 bytes, and 168,060 estimated units, unchanged after empty selections; (4) CrewAI's 56,370 entries exceed the 20,000 ceiling, so its measurement remains null/unknown and is excluded from totals; (5) project-derived N=1 proxies 0, −5,604, and −5,496; (6) sampling, candidate-inventory, provider-cost, and quality qualifications. Evidence: frozen `index.html` lines 18–19 and 35–37; `benchmarks/fixtures/benchmark-result.json`; `benchmarks/README.md`; `benchmarks/public-repositories-2026-11-29.json`; `benchmarks/project-net-cost.md`. This targeted verification is not an exhaustive current revalidation of every outbound claim.

## Prioritized findings

### Medium — Supply accurate page-specific head metadata

Thirteen documentation pages lack descriptions. Several titles are filename labels rather than the task already explained by their main content: `Index · Context X-Ray Audit`, `Generic · Context X-Ray Audit`, `Reference · Context X-Ray Audit`, and `Opencode · Context X-Ray Audit`. Keep the existing body and use its H1/intro as the factual boundary for each page's title and description. Do not describe researched capture routes as shipped live adapters, call estimates provider token usage, or promise savings. This is a metadata-understanding opportunity; a current ranking or indexing failure is not established.

Dependency: shared reviewed metadata source and head renderer. Failure check: all fourteen built pages must have unique, nonempty, accurate metadata and preserve their existing main text. Leading indicator: inspect the actual head after publication; owner-accessible Search Console page/query data can later test relevance without treating metadata changes as a guarantee.

### Low — Offer an accurate maintainer and correction route when supplied by the owner

The evidence registry and public repository provide useful provenance, but explicit maintainer responsibility and the preferred correction route would make the Who question easier to answer. A future owner-reviewed editorial addition can use the real repository issue or maintainer route. No attribution or biography was fabricated in this head-only work.

Dependency: owner-confirmed identity/contact preference and editorial approval. Failure check: a reader should identify the actual responsible project and correction route without guessing an invented credential or organization. Leading indicator: a manual reader task; no tracking script is needed.

### Low — Test comprehension before changing dense technical paragraphs

Ten main paragraphs exceed 80 census words across six pages; the longest is 126 words in `analyzers.html`. Most carry necessary method or limitation detail. No Flesch score was calculated, and paragraph length does not establish a reading failure or ranking issue. If a real reader task exposes difficulty, consider a narrowly reviewed sentence/list adjustment while retaining every qualification. This is optional later editorial work, not an authorized automatic rewrite.

Dependency: task-based reader evidence and visible-copy approval. Failure check: readers should explain the observation boundary and first local-run sequence accurately; a shorter paragraph that loses a qualification fails. Leading indicator: manual comprehension notes.

## Citation readiness and remaining unknowns

The existing definition paragraphs, textual commands, sourced tables, dated evidence and bounded benchmark results provide identifiable passages for readers and extraction tools. This is structural availability, not proof that ChatGPT, Perplexity, Google AI Overviews, or another provider crawls, indexes, ranks, or cites the site. AI visibility, organic demand, traffic, real authority, user comprehension, production semantic accuracy, provider billing savings, and downstream task quality remain unmeasured. The GEO, technical, and agentic specialists own crawler policy and discoverability findings.

No content rewrite, word-count padding, fake credentials/reviews, claim expansion, or AI-only prose is recommended. Re-audit will repeat the fourteen-page counts against the final build and compare main text with this frozen baseline.
