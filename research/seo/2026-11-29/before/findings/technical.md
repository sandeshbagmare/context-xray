# Technical SEO baseline — 2026-11-29

Status: complete HTML/host baseline, corroborated with the pinned bundled page, transport, and raw-render helpers. Business type: open-source developer CLI and documentation, not an assumed paid SaaS, local business, or store.

## Scope and method

The audited local source is the immutable redesigned **pre-SEO** build `.verification/brand-site-20261129` (14 HTML pages). It is not the older public deployment. All 14 files were decoded as UTF-8 and parsed with Python's standard-library HTMLParser, including local targets and fragments. Raw evidence: `.verification/seo/technical-before.json`; reproducer: `.verification/seo/technical_audit.py`. The separate sitemap specialist checked the full local navigation graph in `.verification/seo/sitemap-before.json`.

Public HTTP observations were captured separately against `https://sandeshbagmare.github.io`: origin `/robots.txt` first, then project root, explicit `index.html`, project robots, and project sitemap. These were sequential GETs with a 1.05-second pause and 30-second timeout. No private-address exception, browser sandbox override, paid API, or submission action was used. These live findings describe the **older deployment**, not the local redesign or any future SEO build.

## Repeatable observations

| Check | Frozen pre-SEO result |
|---|---:|
| HTML pages | 14 |
| Nonempty unique title elements | 14/14 |
| Page-specific meta descriptions present | 1/14 |
| Canonical link elements | 0/14 |
| Exactly one H1 | 14/14 |
| Heading-level jumps | 0 |
| HTML language and viewport declared | 14/14 each |
| Accidental meta noindex | 0/14 |
| Broken local files or fragment links | 0 |
| Project-unsafe root-relative links | 0 |
| Duplicate HTML IDs | 0 |
| Reachable from home in one link | 14/14 (including home at depth 0) |
| Directed internal page edges | 86 |
| Open Graph/Twitter metadata | 0/14 |
| JSON-LD | 0/14 |
| XML sitemap / project robots / llms.txt | absent / absent / absent |
| `<img>` elements / missing alt attributes | 0 / 0 (not an alt-text defect) |
| External script resources | 0 |

The existing headings and local links satisfy the audited structural checks. A heading rewrite is not justified by this evidence. Static HTML already contains the content: there is no JavaScript app shell or external script dependency in the 14 parsed files.

## Public-host observations

| URL path | HTTP result | Qualification |
|---|---|---|
| `/robots.txt` | 404 | No valid origin robots file observed |
| `/context-xray/` | 200 | Older deployed HTML; HTTPS and HSTS present |
| `/context-xray/index.html` | 200 | Alternate home URL; canonical preference was absent in frozen local HTML |
| `/context-xray/robots.txt` | 404 | A future file at this project path would not control origin crawling |
| `/context-xray/sitemap.xml` | 404 | Sitemap absent on older deployment |

The two successful HTML responses declare `text/html; charset=utf-8`, HSTS `max-age=31556952`, and `Cache-Control: max-age=600`; neither returned an `X-Robots-Tag`. CSP, X-Frame-Options, X-Content-Type-Options, and Referrer-Policy were absent from those two responses. That is a hosting/security-hardening observation, not evidence of a ranking penalty or an exploit. The CSP on GitHub's 404 response is not a policy on the site's successful HTML response.

Google specifies an origin top-level robots file; `/folder/robots.txt` is not valid for that purpose. Google treats robots 4xx responses other than 429 as no crawl restrictions. Thus the observed origin 404 is **not** an indexing block. This does not prove crawler reachability from every network, Google indexing, or AI citation eligibility. Source: [Google Crawling Infrastructure robots specification](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec), checked 2026-11-29.

## Prioritized recommendations

No Critical issue or proven indexing blocker was observed in this baseline. Priority labels describe the bounded implementation work, not a predicted traffic or ranking gain.

### Medium — Declare one canonical URL per page

- **Observation / first principle:** 0/14 pages declares a preferred canonical; the home document is live at both slash and explicit-index URLs. Canonicals communicate a preference and are not required for indexing.
- **Smallest change:** Generate 14 absolute HTTPS canonicals, with directory-index pages consistently using the directory URL; keep sitemap and `og:url` aligned. Preserve all existing visible content and working links.
- **Dependency:** Final public base URL and per-page output mapping; precedes sitemap/schema URL checks.
- **Failure check:** Any duplicate, relative, off-project, non-HTTPS, fragment-bearing, or incorrect self-canonical; any disagreement with sitemap `loc` or page `og:url`.
- **Leading indicator:** Build metadata check remains 14/14 unique expected canonicals. After publication, inspect Google-selected canonical in owner-authorized Search Console; no canonical selection claim is made now.
- **Authority:** [Google canonicalization guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), checked 2026-11-29. Google can choose another canonical.

### Medium — Supply accurate page-specific descriptions

- **Observation / first principle:** Only the home page has a description. Documentation pages already have distinct content, titles, and H1s; summaries can be grounded in those documents.
- **Smallest change:** Add a truthful, unique description for each documentation page. Treat titles such as environment `Index`/`Generic` as opportunities for clearer page-specific metadata, without changing body copy or claims.
- **Dependency:** Per-page metadata mapping in the existing site builder.
- **Failure check:** Missing/duplicate descriptions or descriptions asserting features, accuracy, cost savings, or integrations absent from the visible document.
- **Leading indicator:** 14/14 expected unique descriptions pass the offline gate. Search snippets remain Google's choice.
- **Authority:** [Google snippet guidance](https://developers.google.com/search/docs/appearance/snippet), checked 2026-11-29; descriptions may be used but do not control every query's snippet.

### Medium — Publish a canonical sitemap as an additional discovery route

- **Observation / first principle:** No sitemap exists in the frozen build or older live project URL. All 14 pages are already internally linked, so this is an additional discovery aid rather than repair of an orphaned site.
- **Smallest change:** Publish a valid XML sitemap containing exactly the 14 public canonical HTML URLs. Do not invent modification dates, priorities, indexing status, or submission success.
- **Dependency:** Canonical URL mapping and build asset-copy checks.
- **Failure check:** Invalid XML; missing, duplicate, off-project or noncanonical URLs; inaccessible deployed sitemap after publication.
- **Leading indicator:** Sitemap inventory set equals the canonical HTML inventory. Owner may submit its exact URL in verified Search Console/Bing Webmaster Tools separately.
- **Authority:** [Google sitemap overview](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview), checked 2026-11-29. A small comprehensively linked site may not need a sitemap; no crawl/index guarantee follows from one.

### Low / outside this repository — Decide the origin robots policy

- **Observation / first principle:** The project repository cannot make `/context-xray/robots.txt` apply at `/robots.txt`. An origin-level file needs the account root Pages repository or a custom-domain deployment.
- **Smallest action:** Document this limitation next to any shipped project robots template. If origin policy is desired, the owner must publish and verify it in the origin-controlling deployment. Do not claim the project file controls Googlebot, OAI-SearchBot, GPTBot or PerplexityBot.
- **Dependency:** An explicit owner decision and write authority over origin deployment; outside this code change.
- **Failure check:** Audit or documentation presents the project file as operative REP policy; origin URL still returns 404 after an owner-requested origin change.
- **Leading indicator:** Recheck exact origin `/robots.txt` after any hosting/policy change.

### Low / hosting follow-up — Review successful-response security headers

- **Observation / first principle:** Successful live HTML lacks several optional hardening headers; HTTPS and HSTS are present. Source is static and has no external scripts in the baseline.
- **Action:** If an origin configuration or hosting change is later authorized, review a compatible CSP and other headers against real rendered behavior. Do not add a brittle generic CSP solely for an SEO score.
- **Failure check:** A policy blocks the embedded font, stylesheet, navigation, or future valid asset; a report describes header presence as a direct ranking guarantee.
- **Leading indicator:** Successful 200-response header inventory and browser console remain clear after hosting changes.

## Measured checklist and unknowns

A repeatable **local observable technical checklist**, not the skill's full SEO Health Score, has eight equally weighted checks: all 14 source pages are UTF-8 HTML with titles; no meta noindex; all 14 reachable within three clicks; zero broken local targets/fragments; zero root-relative project-unsafe links; all HTML below 2 MB; expected self-canonical on every page; valid canonical sitemap. Baseline: **6/8 = 75%**. This deliberately small evidence subset must not be represented as indexing, field CWV, traffic, accessibility or security certification.

| Technical category | Baseline status | Measured / missing |
|---|---|---|
| Crawlability | Pass with optimization opportunities | Static links intact; no sitemap; origin robots 404 is not a crawl block |
| Indexability | Warn; actual indexing unknown | No noindex; missing canonical preferences; Search Console not supplied |
| Security | Partial observation | Trusted, host-covered TLS 1.3 certificate; HTTPS/HSTS; bundled transport helper completed |
| URL structure | Pass in local inventory | Descriptive local paths, no project-unsafe links; bundled helper confirms one-hop origin HTTP 301 to HTTPS; advertised project URL is HTTPS |
| Mobile | Source precheck passes | Viewport 14/14; visual/touch/overflow checks belong to visual specialist |
| Core Web Vitals | Not measured here | No CrUX/INP field data or lab estimate inferred from HTML |
| Structured data | None present | 0/14 JSON-LD; schema specialist owns appropriateness/validation |
| JavaScript rendering | Static-source pass | Initial HTML contains content; no external scripts; bundled raw live helper agrees `is_spa=false`; no rendered DOM comparison claimed |
| IndexNow | Not established | No submission performed or implied |

The next audit must rerun the same 14-page source and URL-set checks against the frozen post-SEO build, then verify published HTTP assets only after an independently authorized deployment. Google indexing, chosen canonicals, field performance, organic traffic, and AI citations remain unknown without their own evidence.


## Canonical bundled helper corroboration

The installed pinned launcher doctor returned `ready: true`, `browser_ready: true`, plugin `2.6.3`, Python `3.14`, and no readiness reasons. The following exact helper families ran through the canonical launcher (PowerShell invocation uses Git Bash):

```powershell
& 'C:/Program Files/Git/bin/bash.exe' 'C:/Users/bagma/.codex/skills/seo/scripts/claude-seo' run transport_check.py https://sandeshbagmare.github.io/context-xray/ --timeout 15 --json
& 'C:/Program Files/Git/bin/bash.exe' 'C:/Users/bagma/.codex/skills/seo/scripts/claude-seo' run render_page.py https://sandeshbagmare.github.io/context-xray/ --mode never --json --max-text 2000
& 'C:/Program Files/Git/bin/bash.exe' 'C:/Users/bagma/.codex/skills/seo/scripts/claude-seo' run page_checks.py --file <each-frozen-HTML-file> --base-url <corresponding-live-URL> --json
```

`page_checks.py` processed all 14 frozen local pages, reporting 45 checks per page (630 tool checks; not 630 independent SEO facts). Raw results are `.verification/seo/page-checks-before/*.json`; tracked summary is `before/page-checks-summary.json`. It independently reported 13 missing descriptions, 14 missing canonicals and 14 missing Open Graph groups; no Critical or High issue. Five short-title and two lexical title/content warnings are **tool heuristics**, not evidence of a Google minimum-title-length rule or proof of irrelevance. Precise page titles should be improved where their meaning needs it, not padded to satisfy a character count.

The raw live helper returned HTTP 200, `is_spa: false`, `mode_used: raw`, `too_large: false`, no error, and no render diagnostics. `js_gap` and `sandbox` were null because `--mode never` did not launch a browser. This corroborates the raw response only; a raw-versus-rendered DOM comparison was not performed by this specialist. Raw result: `.verification/seo/technical-render-live.json`.

The transport helper verified a trusted TLS 1.3 certificate covering `sandeshbagmare.github.io`, valid from 2026-09-30 to 2026-12-29, and a one-hop permanent HTTP 301 from the **origin root** to its HTTPS root. It does not establish project-path redirect behavior. Successful project HTML returns HTTPS 200 and HSTS. The helper emitted these findings, retained without hiding their context:

| Helper finding | Raw severity | Audit disposition |
|---|---|---|
| `tls-sibling-not-covered` | Medium | The automatic `www.sandeshbagmare.github.io` probe fails hostname verification. This is an unadvertised nested sibling of a managed Pages subdomain, not an observed advertised site variant or a defect in the actual public host's verified certificate. No change to this repository recommended. |
| `hsts-weak` | Low | Actual header has a long max-age but lacks includeSubDomains/preload; shared-host origin configuration, not a project HTML SEO fix. Preload eligibility/inclusion is not established. |
| `csp-missing` | Low | Compatible hosting-level hardening opportunity; not a demonstrated ranking penalty. |
| `nosniff-missing` | Low | Hosting-level hardening opportunity. |
| `clickjacking-protection-missing` | Low | Hosting-level hardening opportunity. |
| `www-sibling-unreachable` | Info | Same unadvertised sibling comparison as above. |
| `referrer-policy-missing` | Info | Browser default applies. |
| `permissions-policy-missing` | Info | Hosting-level optional hardening observation. |

Full raw transport result: `.verification/seo/technical-transport-live.json`. No browser sandbox warning was produced by these non-browser technical checks. The origin robots limitation remains open and is not repaired by adding a project-path file.
