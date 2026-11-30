# External owner actions after deployment

Recorded: 2026-11-30. These actions require account access, origin control, external data or observation over time. They were not performed by the local audit or by publishing this project. The before/after implementation evidence is in `AFTER-AUDIT.md`; the current local audit and final public-delivery receipts are recorded separately by the coordinator.

| Action | Required evidence and completion condition |
|---|---|
| Verify the appropriate Google Search Console property and submit the project sitemap | Use the actual owner account, submit `https://sandeshbagmare.github.io/context-xray/sitemap.xml`, inspect the homepage and representative nested documentation URLs, and retain dated inspection results. A published sitemap is not proof of indexing. Review only AI inclusion/reporting controls actually available in that account; this run did not inspect account settings. |
| Verify Bing Webmaster Tools and submit the same canonical sitemap | Confirm property ownership and inspect the returned submission/indexing status. No Bing account configuration, submission or IndexNow activation was performed. |
| Decide origin-level crawler policy separately | The project's `/context-xray/robots.txt` is informational. An authoritative `/robots.txt` requires the account-level Pages root repository or a controlled custom domain. Review the desired crawler groups before an independently authorized origin change, then fetch the exact origin file to verify it. |
| Obtain real field and search-performance observations | Use available Search Console/CrUX or owner analytics data, separated by page and device. Insufficient traffic or unavailable access remains unknown. Local timing medians, metadata coverage and successful deployment do not establish field Core Web Vitals, INP, traffic or ranking gains. |
| Measure project-specific backlinks and AI referrals/citations | Use accessible, verifiable incoming-link and platform evidence. A shared `github.io` host/domain lookup cannot establish this project's backlink profile. No paid source, outreach, disavow action, traffic trend or citation result is implied. |
| Verify social-platform fetching after the new artifact is live | Check the actual fetched image and preview on the platforms the owner uses; retain the observed result. A valid local 1200-by-630 PNG and Open Graph/Twitter metadata do not establish any platform's cached preview. |

The `llms.txt` file is experimental discovery material. It does not prove crawler adoption, model use, rankings or citations. No Substack publication is part of this work.

Sources and bounded evidence: [technical audit](../before/findings/technical.md), [sitemap audit](../before/findings/sitemap.md), [GEO audit](../before/findings/geo.md), [agent access audit](../before/findings/agentic.md), [backlink audit](../before/findings/backlinks.md), [installation verification](../installation.md), and [controlled performance findings](findings/performance.md).
