# Backlink evidence — baseline

Audit date: 2026-11-29. Target: `https://sandeshbagmare.github.io/context-xray/`.

Status: complete for the available Tier 0 evidence. The installed canonical launcher completed credential detection, a Common Crawl lookup, and the required backlink report validator. Validator status: **PASS**, with zero errors, zero warnings, and one informational caution against treating an unsuccessful lookup as low authority. No website or application source files were modified by this specialist.

## Scope and sufficiency

Backlink Health Score: **INSUFFICIENT DATA (0/7 factors scored)**. Individual factor scores: **Not Assessed**. No numeric health, authority, toxicity, or individual factor score is supported by the collected evidence.

The pinned `seo-backlinks` skill requires four of seven measured factors before a health score and forbids numeric scoring when Common Crawl is the only source. Actual safe credential detection returned Tier 0: Moz unavailable, Bing Webmaster unavailable, and Keywords Everywhere unavailable; no backlink API configuration directory exists. The available tier is Common Crawl plus verification of any explicitly known incoming links. No incoming-link list was supplied, so the verification crawler was not given invented source URLs. No external outreach, backlink submissions, paid API calls, or disavow actions were performed.

Common Crawl graph data aggregates hosts or pay-level domains, not URL paths. Any lookup for `sandeshbagmare.github.io` cannot isolate the `/context-xray/` project from other projects on the same host. A graph rank would be a low-confidence host/domain observation, not a Google ranking, traffic measurement, backlink count, or project authority score. Common Crawl's current release announcement describes PLD aggregation using the Public Suffix List; its statistics page limits its built-in domain lookup to domains appearing in the top 1,000 in at least one release. Failure to find this site there would not establish no backlinks. Sources checked 2026-11-29: [Common Crawl web graph statistics](https://commoncrawl.github.io/cc-webgraph-statistics/) and [September–November 2026 release](https://www.commoncrawl.org/blog/host--and-domain-level-web-graphs-september-october-and-november-2026).

## Seven-section coverage

| Section | Baseline status | Score | Required missing evidence |
| --- | --- | --- | --- |
| Profile overview | Not Assessed | Not Assessed | Project-specific link/referring-domain data; no exact Common Crawl node returned |
| Anchor text distribution | Not Assessed | Not Assessed | Verified incoming anchors or a configured data source |
| Referring-domain quality | Not Assessed | Not Assessed | Actual referring-domain inventory |
| Toxic links | Not Assessed | Not Assessed | Verified suspect links and their context |
| Top pages by backlinks | Not Assessed | Not Assessed | Page-level incoming-link counts |
| Competitor gap | Not Assessed | Not Assessed | Named comparable projects and measured incoming links |
| New/lost backlinks | Not Assessed | Not Assessed | Dated comparable link snapshots |

## Actual public-data lookup

The canonical `commoncrawl_graph.py sandeshbagmare.github.io --timeout 15 --json` command completed on 2026-11-29 at 10:48:55 UTC. Its selected release was `cc-main-2026-sep-oct-nov`, from a fresh lookup rather than cache. The raw response labeled itself `success`, returned null PageRank, PageRank rank, harmonic centrality, centrality rank, and host count, and returned `in_crawl: false` and `in_rankings: false`.

**Interpretation: graph presence and rankings are unknown.** No exact node was returned. The pinned script does not expose whether a negative lookup covered each complete file: it imposes a 500 MiB compressed stream cap, and catches a read timeout without adding a completion flag. The result therefore cannot distinguish complete absence from a search stopped by a limit. Do not summarize this response as “no backlinks,” “not crawled,” “low authority,” or “below a ranking threshold.” No rank, referring-domain count, Google search rank, DA/PA, spam score, or backlink health score was measured for this project.

Source label: Common Crawl canonical command, low-confidence domain-level lookup with a documented completeness limitation. The automated validator's informational text says an absent node may be new or niche; manual review applies the stricter unknown interpretation because of the observed script limits.

## Prioritized actions outside the code

No backlink defect is established, so no remediation, artificial link target, or disavow file is recommended. A useful optional next step is owner-authorized access to a verified property's link reports, followed by a dated export scoped to `/context-xray/`. Measure coverage before drawing conclusions. This depends on property access, which is not available in this audit. It fails to resolve the limitation if the export remains host-wide or lacks source and target URLs. A leading indicator is a saved export containing dated source URLs, target URLs, and method notes.

For future project communication, share accurate documentation and reproducible evidence where it is directly useful and permitted. Do not buy ranking links, automate submissions, or impose reciprocal-link requirements; Google's current spam policy lists manipulative link creation among link-spam practices. [Google Search spam policies](https://developers.google.com/search/docs/essentials/spam-policies), checked 2026-11-29. No sharing or posting was performed.

## Method and limitations

Instructions: AgriciDaniel/claude-seo commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`, `skills/seo-backlinks/SKILL.md`, `agents/seo-backlinks.md`, and `skills/seo/references/free-backlink-sources.md`. Source comparison percentages and generic anchor/authority thresholds in that reference are not applied as established facts about this project.

The pinned Common Crawl script streams a maximum of 500 MiB per compressed graph file. The current release's domain ranks file is approximately 2.5 GiB and vertices file approximately 1006.8 MiB, per the official release announcement. Therefore a lookup that exhausts the tool's cap or times out cannot establish complete graph absence. The final report must distinguish a returned exact node from an incomplete search or failed download.

## Reproducible evidence

Raw, ignored evidence is under `.verification/seo/`: `backlinks-auth.json`, `backlinks-commoncrawl.json`, `backlinks-commoncrawl-stderr.txt` (empty), `backlinks-report.json`, and `backlinks-validation.json`. The report JSON preserves the raw Common Crawl response separately from its qualified manual interpretation. The credential raw file contains service availability and paths, not secret values; this public report only records availability booleans.

Commands executed through Git Bash and the installed launcher:

```bash
"C:/Users/bagma/.codex/skills/seo/scripts/claude-seo" doctor --json
"C:/Users/bagma/.codex/skills/seo/scripts/claude-seo" run backlinks_auth.py --check --json
"C:/Users/bagma/.codex/skills/seo/scripts/claude-seo" run commoncrawl_graph.py sandeshbagmare.github.io --timeout 15 --json
"C:/Users/bagma/.codex/skills/seo/scripts/claude-seo" run validate_backlink_report.py --report .verification/seo/backlinks-report.json --json
```

No browser render was required for this backlink scope. No browser-sandbox setting was changed. A later local metadata re-audit cannot demonstrate a backlink gain; any reused external baseline must retain this collection time and these limits. A new backlink assessment would require new observed incoming-link evidence, rather than an assumed improvement from the code changes.
