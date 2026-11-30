# AI search / GEO baseline — Context X-Ray Audit

Audit date: 2026-11-29. Specialist: `seo_geo`. Status: completed baseline, with explicit visibility and access limits.

## Scope and method

The inspected product is an open-source developer CLI, offline review workbook and optional phase skills. It is not classified as a paid SaaS, local business, publisher or ecommerce site.

The local baseline is the immutable redesigned pre-SEO build `.verification/brand-site-20261129`, containing 14 HTML pages. The public deployment at `https://sandeshbagmare.github.io/context-xray/` predates that build. Local HTML observations and live hosting observations are therefore reported separately. No source content, crawler policy, platform configuration or website file was modified by this specialist.

Pinned guidance read: Claude SEO 2.6.3, commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`; `seo-geo/SKILL.md`, its two reference files and `seo/agents/seo-geo.md`. Current primary platform documentation was separately checked on 2026-11-29; bundled statistics and speculative mention/citation correlations were not used.

The local evidence extractor uses BeautifulSoup to inspect the actual `main` element and trafilatura to remove boilerplate before passage review. It performs no HTTP or model calls. Evidence: `.verification/seo/geo-before.json`, produced with:

```powershell
& 'C:\Users\bagma\.codex\skills\seo\.venv\Scripts\python.exe' '.verification/seo/geo_offline_audit.py' '.verification/brand-site-20261129' '.verification/seo/geo-before.json'
```

This is an original offline audit helper, not an invocation of a bundled Claude SEO script. The helper asserts the frozen 14-page scope and nonempty main-content extraction. The underlying HTML hashes are stored per page. Hosting evidence is shared from the technical specialist's `.verification/seo/technical-before.json` rather than duplicated requests.

## Observed readiness

| Repeatable observation | Baseline numerator / denominator | Meaning and limit |
|---|---:|---|
| Pages with nonempty boilerplate-stripped main text | 14/14 | Important content exists in raw HTML; a JavaScript app shell is not hiding it. |
| Pages without external or executable inline scripts | 14/14 | These documentation pages do not need JavaScript execution to expose their main text. |
| Pages with main paragraphs | 14/14 | All page bodies have extractable prose. |
| Pages with exactly one H1, language and viewport declarations | 14/14 each | Measured by the technical specialist. |
| Pages with heading-level gaps | 0/14 | Measured by the technical specialist. |
| Pages reachable from the homepage through local links | 14/14 | Measured by the sitemap specialist. |
| Pages with native tables | 6/14 | A descriptive count, not a target; prose pages do not require tables. |
| Pages with code examples | 10/14 | A descriptive count, not a target. |
| Pages with canonical links | 0/14 | Page identity metadata is absent. |
| Pages with meta descriptions | 1/14 | Thirteen documentation pages lack a concise page description. |
| Pages with JSON-LD | 0/14 | Optional entity/page descriptions are absent; special AI schema is not required. |
| Project sitemap, `llms.txt`, `llms-full.txt` | absent | The optional llms files receive no citation-ranking weight. |

This specialist does not issue a platform score or a predicted citation rate. Google AI Overviews / AI Mode visibility, ChatGPT Search visibility and Perplexity visibility were not measured with authenticated platform tools. A composite GEO score would combine these unknowns with unmeasured offsite authority and imply evidence that is not available. The table supplies reproducible implementation counts for the coordinator's explicitly defined, observable audit score; that score must remain distinct from platform performance.

## Platform controls, checked against current primary sources

Google says AI Overviews and AI Mode use the usual Search foundations; a supporting page must be indexed and snippet-eligible, with no guaranteed crawl, index or serving outcome. Its AI guide rejects special AI files, forced chunking, AI-only phrasing and inauthentic mentions as necessary tactics. Structured data should remain truthful and match visible content. [Google AI features](https://developers.google.com/search/docs/appearance/ai-features), [Google AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).

OpenAI distinguishes `OAI-SearchBot` for ChatGPT Search from `GPTBot` for foundation-model training. `ChatGPT-User` is a user-triggered fetcher and is not the Search opt-out control; robots rules may not apply to it. A training-bot policy must not be presented as proof of Search access. [OpenAI crawler documentation](https://developers.openai.com/api/docs/bots).

Perplexity distinguishes `PerplexityBot`, which surfaces and links sites in Search and is not used for foundation-model training, from `Perplexity-User`, which fetches for user requests and generally ignores robots rules. [Perplexity crawler documentation](https://docs.perplexity.ai/docs/resources/perplexity-crawlers).

| Agent / surface | Verified policy purpose | Baseline hosting observation | What remains unknown |
|---|---|---|---|
| `Googlebot` / Google Search and AI features | Search discovery and the Search eligibility foundation | Origin `/robots.txt` returned 404; no origin rules observed. Live homepage 200 with no X-Robots-Tag. | Actual Googlebot requests, indexing, snippet eligibility, account settings and AI-feature visibility. |
| `OAI-SearchBot` / ChatGPT Search | Search crawler | No origin robots rules observed. | Successful verified bot fetches, inclusion or citation. |
| `GPTBot` / OpenAI training | Training crawler; independent of Search policy | No origin robots rules observed. | Whether content has been fetched or used for training. No training-policy choice is made by this audit. |
| `ChatGPT-User` | User-triggered access, not automatic Search indexing | No authenticated bot request test performed. | Success for a real user-triggered request. |
| `PerplexityBot` / Perplexity Search | Search crawler, not foundation-model training | No origin robots rules observed. | Successful verified bot fetches, inclusion or citation. |
| `Perplexity-User` | User-triggered access | No authenticated bot request test performed. | Success for a real user-triggered request. |

The origin response was `https://sandeshbagmare.github.io/robots.txt` → 404, not a parsed allow-all file. A spoofed user-agent fetch would still not authenticate any platform bot. No per-platform access guarantee is made.

### GitHub Pages control boundary

A file published by this project at `/context-xray/robots.txt` cannot control crawling of the origin. Robots rules belong at the domain or subdomain root and apply to that host's paths. This repository can publish a project-scoped artifact, but the actual control requires the owner to change the account-level site/root repository or use a controlled custom domain. This is an external action, not a resolved code fix. [Google robots placement documentation](https://developers.google.com/crawling/docs/robots-txt/create-robots-txt).

### Optional llms map

Neither local `llms.txt` nor `llms-full.txt` exists in this baseline. A minimal file at `/context-xray/llms.txt` can offer an explicit developer-documentation inventory, with absolute URLs and the limitations/evidence pages near the top. It should identify the project's limited observation boundary and link to the 14 canonical pages rather than copy or embellish product claims. Domain-root discovery conventions are separate from this project's path.

Google explicitly states that llms files do not improve or harm Google Search visibility or rankings because Search ignores them. Treat this file as an experimental convenience for compatible consumers, with **zero ranking or citation weight** and no promise that OpenAI or Perplexity consumes it. `llms-full.txt` is not needed for this small site. [Google AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).

## Passage-level assessment

These are human-reviewed examples from boilerplate-stripped extraction, checked against the raw HTML; they are not a model-produced prediction of citation selection.

- `installation.html#install-and-run-locally` starts by identifying the Python CLI, distribution/command name and module, then distinguishes Python analysis from local workbook JavaScript. Concrete commands and Python requirements support the reader's next action. Preserve the adjacent qualification that a source install does not imply PyPI publication.
- `limitations.html#what-an-audit-can-establish` gives a short direct statement of the observation boundary, followed by a table distinguishing what each evidence type supports from what it cannot establish. This is a useful extractable answer for questions about request exports versus provider-final context.
- `analyzers.html#what-the-analyzers-can-establish` directly separates observable text patterns from semantic hypotheses and links the evidence/capability registries. The following table keeps each analyzer's finding boundary and exclusions together. Preserve those exclusions when summarizing.
- `environments/generic.html#import-an-explicit-request` describes authorized, explicitly supplied exports, one-request-at-a-time handling, provenance and redaction limitations. The introduction and commands answer a focused developer task without needing extra copy.
- `index.html#benchmarks` discloses four completed unchanged inventories and a fifth coverage limit. The accompanying method, denominators and unknown provider usage/billing/task quality are part of the result, not expendable caveats. No claim of production savings should be inferred.

No keyword stuffing, word-count padding, artificial 130–170-word blocks, FAQ schema, invented bylines, fake credentials, reviews, pricing or new product claims is recommended. The existing dated evidence, exact sources and limitations are more useful than adding generic AI-search prose.

## Prioritized action plan

| Priority | Bounded action and first principle | Dependency / failed-outcome check | Leading indicator |
|---|---|---|---|
| Medium | Add unique canonical URLs and concise accurate descriptions to the 14 existing pages; publish an exact sitemap. This closes observed identity/discovery gaps. | Implement through the deterministic renderer and reviewed metadata source. Fail if any canonical/description is missing, duplicated or disagrees with a sitemap URL. | Local checks report 14/14 consistent identities and 14 exact sitemap URLs. |
| Medium, external | After approved publication, verify the correct Pages property and inspect the homepage plus representative docs in Search Console. Indexing and snippet eligibility are currently unknown. | Requires owner access and actual deployment. Fail if live HTML differs from the reviewed artifact or platform inspection identifies a blocking state. | Dated owner-visible index coverage and inspection results; do not substitute an unauthenticated site search. |
| Low, optional | Publish a minimal project-path llms map with limitations/evidence links and all canonical docs. It is a convenience file, not a ranking lever. | Depends on frozen canonical inventory. Fail if any link breaks or summaries omit material limits. | Deterministic link/inventory checks; no assumed citation lift. |
| Low, external | If the owner wants an explicit bot policy, manage origin `/robots.txt` through the account-root site or a custom domain; choose training policies separately. There is no observed robots block to repair now. | Requires authority over the origin. Fail if the owner edits only `/context-xray/robots.txt` while expecting origin policy to change. | Origin fetch returns the intended text rules and sitemap location. |
| Ongoing, external | Maintain authentic dated release/evidence links and answer relevant developer questions with reproducible examples. Offsite brand presence was not measured. | No posting, directory submissions, paid links, Wikipedia fabrication or account actions are authorized by this audit. Fail if a public summary loses its benchmark boundary or implies unmeasured savings. | Reviewed documentation freshness and real referral/query evidence if later provided. |

## Unknowns and exclusions

No paid SEO API, platform citation tracker, authenticated Search Console, production analytics or verified server logs was used. Wikipedia, Reddit, YouTube and LinkedIn brand presence was not measured; absence is not claimed. Actual AI crawler visits, referrals, rankings, indexing, citations, provider usage, billing and downstream task quality remain unknown. No score, content change or optional discovery file can establish those outcomes.

One documentation fetch batch hit a gateway concurrency 429. The current official pages already retrieved above support the stated policy claims; no inference was drawn from the failed additional request. No browser rendering or sandbox configuration was performed by this specialist.
