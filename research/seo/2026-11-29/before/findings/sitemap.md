# Sitemap and site architecture - pre-SEO baseline

Audit date: 2026-11-29. Specialist: sitemap. Status: baseline complete (offline build inventory plus separately labeled live discovery). No site source was changed by this audit.

## Scope and method

The immutable redesigned pre-SEO build is `.verification/brand-site-20261129` (14 HTML pages, 17 files). A bounded, offline `HTMLParser` pass inspected every HTML file, collected local anchors and IDs, built the directed page graph, and traversed from `index.html`. It did not fetch or execute page content. Reproducer: `.verification/seo/sitemap_audit.py`; raw result: `.verification/seo/sitemap-before.json`. Public, exact inventory: `exact-url-inventory.json` beside this report. No 500-page crawl limit was approached; the offline graph has no request concurrency or robots interaction.

The live project URL, `https://sandeshbagmare.github.io/context-xray/`, is an older deployment. Live host observations must not be presented as measurements of this redesigned build. The official skill discovery helper normalizes a supplied URL to its origin: its root sitemap probes do not alone cover the project subdirectory. The live appendix retains both origin discovery and the explicit project sitemap result.

## Observed checks

| Check | Baseline | Result |
|---|---:|---|
| HTML page inventory | 14 | Complete bounded build |
| Reachable from homepage | 14/14 | Pass |
| Maximum shortest path from homepage | 1 link | Pass |
| Orphan pages, excluding homepage | 0/13 | Pass |
| Unique directed HTML page graph edges | 86 | Descriptive count |
| Broken local fragment targets | 0 | Pass |
| Broken local anchor href targets | 0 | Pass |
| Pages with exactly one H1 | 14/14 | Pass |
| Pages with a meta `noindex` token | 0/14 | Pass for that observed signal; not proof of Google indexation |
| Pages with a canonical link element | 0/14 | Missing preferred-URL declaration |
| `sitemap.xml` in the build | Absent | Discovery opportunity |
| `robots.txt` in the project build | Absent | Host-origin scope caveat below |
| Location pages | 0 | 30/50 location-page quality gates not applicable |
| Sitemap XML syntax, URL duplicates, `lastmod`, status and size validation | Not applicable | No built sitemap exists to validate |

All 14 pages have a distinct documentation purpose or the product homepage. This is an open-source developer software/documentation site, not a local-service, storefront, or mass-generated location site. The skill's generic commercial-page word thresholds are not used to invent a thin-content failure for focused technical documentation; the content specialist assesses usefulness and evidence separately.

## Prioritized recommendations

### Medium - publish one deterministic, complete project sitemap

Observation: the build has no sitemap, despite an enumerable set of 14 reachable pages. Add a UTF-8 XML urlset at `/context-xray/sitemap.xml` containing exactly the final 14 preferred HTTPS URLs. Derive membership from the reviewed site/page inventory and test it against the built HTML inventory. Do not include `.json`, CSS, anchors, duplicate index aliases, or unreviewed pages. At this size one urlset is sufficient. Do not add `lastmod` without a trustworthy per-page significant-change source; omit `priority` and `changefreq`.

Dependency: settle the index-page canonical policy and page canonical metadata first, then keep the sitemap and metadata identical. Failure test: final sitemap URL set differs from the canonical page set; contains a duplicate, noindex/redirected/error URL; or cannot be fetched after deployment. Leading indicator: the offline build check asserts 14 unique canonical entries, then a deployment check requests all listed URLs. An accepted sitemap does not establish indexation or ranking.

### Medium - declare consistent preferred URLs for index aliases

Observation: none of the 14 built pages declares `rel=canonical`. Proposed policy: directory URLs for the two index pages (`/context-xray/` and `/context-xray/environments/`), with the other 12 exact `.html` URLs. The final metadata owner must choose and apply one policy consistently. Existing relative `.html` links resolve to the same content and are not a broken-link defect. Do not count both an index filename and its directory URL as separate sitemap pages.

Dependency: canonical declaration and sitemap generation must use the same reviewed page inventory. Failure test: more than one canonical per page, a canonical resolving to unrelated content, or canonical/sitemap mismatch. Leading indicator: deterministic head/URL validation in the build.

### External owner action - origin-level robots discovery and search verification

`/context-xray/robots.txt` cannot govern crawler access on this GitHub Pages origin. A useful operative file would be `https://sandeshbagmare.github.io/robots.txt`, controlled by the user-site/root repository or a future custom domain. If that owner chooses to expose a root robots file, its sitemap declaration must name the absolute project sitemap URL. Do not edit another repository or claim a project robots asset fixes origin policy. Alternatively, after deployment and verified property ownership, the owner can submit the exact project sitemap through Search Console. This audit performs no submission, property verification, or external account change.

## Proposed exact canonical inventory

The following is a proposed canonical policy, not proof these URLs are indexed. `Incoming pages` counts distinct other HTML source pages linking to each built file. `Depth` is the shortest offline path from the homepage.

| Built page | Preferred URL | Incoming pages | Depth |
|---|---|---:|---:|
| `analyzers.html` | https://sandeshbagmare.github.io/context-xray/analyzers.html | 4 | 1 |
| `environments/claude-code.html` | https://sandeshbagmare.github.io/context-xray/environments/claude-code.html | 2 | 1 |
| `environments/codex.html` | https://sandeshbagmare.github.io/context-xray/environments/codex.html | 2 | 1 |
| `environments/copilot.html` | https://sandeshbagmare.github.io/context-xray/environments/copilot.html | 2 | 1 |
| `environments/cursor.html` | https://sandeshbagmare.github.io/context-xray/environments/cursor.html | 2 | 1 |
| `environments/generic.html` | https://sandeshbagmare.github.io/context-xray/environments/generic.html | 8 | 1 |
| `environments/index.html` | https://sandeshbagmare.github.io/context-xray/environments/ | 3 | 1 |
| `environments/opencode.html` | https://sandeshbagmare.github.io/context-xray/environments/opencode.html | 2 | 1 |
| `index.html` | https://sandeshbagmare.github.io/context-xray/ | 13 | 0 |
| `installation.html` | https://sandeshbagmare.github.io/context-xray/installation.html | 13 | 1 |
| `limitations.html` | https://sandeshbagmare.github.io/context-xray/limitations.html | 8 | 1 |
| `reference.html` | https://sandeshbagmare.github.io/context-xray/reference.html | 4 | 1 |
| `techniques.html` | https://sandeshbagmare.github.io/context-xray/techniques.html | 4 | 1 |
| `updating.html` | https://sandeshbagmare.github.io/context-xray/updating.html | 5 | 1 |

## Current primary guidance

Google advises fully qualified canonical URLs in a UTF-8 sitemap, subject to 50,000-URL/50 MB limits. A sitemap placed in the project directory covers its descendants unless submitted through Search Console. A sitemap is a discovery hint, not an indexation guarantee. Google ignores `priority` and `changefreq`; `lastmod` needs a consistently accurate significant-change date. Source: [Build and submit a sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), checked 2026-11-29.

Google requires robots.txt at the host's top-level directory; a file in a subdirectory is not an operative robots file. Source: [How Google interprets robots.txt](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec), checked 2026-11-29.

## Limitations

No Google Search Console, index coverage, traffic, rank, or field-user measurements are implied. Local HTML reachability is not evidence that a crawler has visited or indexed a page. The old deployed site and redesigned offline build remain distinct. The isolated runtime was verified ready before official live discovery; no safety restriction was bypassed for localhost.

## Live host observations (older deployment)

The technical specialist recorded sequential public HTTPS GETs with origin robots checked first, a 1.05-second interval, 30-second timeout, and no SSRF override. Evidence: `.verification/seo/technical-before.json`, `live.responses` (HTTP Date headers 2026-11-29 10:32:00-10:32:08 GMT). These are host/deployment facts, not measurements of the immutable redesigned files.

| Requested URL path on `sandeshbagmare.github.io` | HTTP result |
|---|---:|
| `/robots.txt` | 404 |
| `/context-xray/` | 200 |
| `/context-xray/index.html` | 200 |
| `/context-xray/robots.txt` | 404 |
| `/context-xray/sitemap.xml` | 404 |

The root and explicit home-index responses share SHA-256 `9dae55669181e6b5f69b05ca80ea6170b63d8eef5874f1b22d83073311dbd53c`; both aliases serve identical old-deployment content. A project sitemap was not available at the intended path at this observation time. The official origin discovery below independently confirms its own checked paths; it does not infer those results from the project 404.

## Official installed-helper discovery

The installed pinned v2.6.3 canonical launcher passed `doctor --json` (`ready: true`, `browser_ready: true`, Python 3.14, manual mode, no reasons). It then ran:

```powershell
& 'C:\Program Files\Git\bin\bash.exe' -lc '"$HOME/.codex/skills/seo/scripts/claude-seo" run sitemap_discovery.py https://sandeshbagmare.github.io/context-xray/ --expand --json'
```

Raw structured result: `.verification/seo/sitemap-discovery-live-before.json`. The supplied project URL was normalized by the helper to origin `https://sandeshbagmare.github.io`. The helper reported no robots sitemap declarations and a robots HTTP 404 warning. It checked `/sitemap.xml`, `/sitemap_index.xml`, `/sitemap-index.xml`, and `/wp-sitemap.xml`; all four returned HTTP 404. Its `found` array is empty; `expanded.totals` reports 0 sitemap files, 0 total URLs, 0 unique URLs, 0 duplicates, 0 invalid locations; `expanded.truncated` is false. These zero URL counts describe this discovery result, not the size of the actual site. The helper's bounded native discovery probes were separate from the offline page graph; no live page crawl was needed.

Conclusion: no sitemap was found by the official helper in origin declarations/common locations at audit time, and the technical specialist's separate explicit project-path request also returned 404. These observations support adding the project sitemap while retaining the origin-level discovery action for the owner.
