# Agent accessibility and discovery — baseline

Checked 2026-11-29. Specialist scope: agent-facing page semantics, accessibility-tree names, keyboard navigation, access policy, and discovery. This is an open-source developer CLI/documentation site, with no transactional forms in the inspected build.

## Inputs and limits

- **Unpublished site:** immutable `.verification/brand-site-20261129`, all 14 HTML pages. An independent Playwright Chromium/CDP audit served only these built files on loopback, disabled page JavaScript, and blocked external requests. It did not change the installed skill's SSRF configuration or score this build with the upstream heuristic.
- **Published site:** `https://sandeshbagmare.github.io/context-xray/`, the older deployment. The canonical installed `claude-seo` launcher acquired this separately. These measurements do not describe the unpublished redesign.
- **Installed method:** `seo-agentic` 2.6.3, pinned upstream commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`; the skill, agent definition, and its six references were read. Vendor-matrix facts dated September 23 were over 60 days old, so the current claims below use freshly checked primary sources.
- **Lighthouse Agentic Browsing:** unavailable for both mobile and desktop. The actual PSI calls returned HTTP 429, anonymous daily quota exceeded. No `X/N`, denominator, Lighthouse version, or per-audit result was obtained; none is estimated. Field CWV and verified-bot behavior are also unmeasured.

## Results

| Observable check | Baseline result | Evidence |
|---|---:|---|
| Main content present with page JavaScript disabled | 14/14 pages | Independent local browser audit |
| Exactly one `main` and one H1 | 14/14 pages | Independent DOM audit |
| Native anchors | 429 across 14 pages | DOM count, not unique destinations |
| Unnamed exposed interactive accessibility-tree nodes | 0 | Chromium CDP tree, all 14 pages |
| Non-native `onclick` widgets / hidden focusable descendants / positive `tabindex` | 0 / 0 / 0 | Scoped DOM checks |
| Forms / input controls / executable page scripts | 0 / 0 / 0 | All 14 pages; JSON-LD is excluded from executable-script count |
| Visible overflowing table scrollports missed by an actual Tab cycle at 390 px | 6 | Listed below |
| Live homepage upstream Agent-UX heuristic | 100/100, complete | Older published homepage only; 715 tree nodes, 28 exposed interactive nodes, none unnamed |
| Live origin `/robots.txt` / `/llms.txt` | 404 / 404 | Canonical `agentic_check.py` |
| Live unknown-origin-path handling | 404 | No catch-all HTTP 200 in the actual probe |
| Live Markdown content negotiation / advertised alternates | HTML response / none | `Accept: text/markdown` returned `text/html`; no `Vary: Accept` |

The 100/100 figure is the installed tool's narrow local heuristic, not a Lighthouse result, SEO Health Score, conformance certificate, or evidence of agent task success. It also does not check the six documentation scrollports. The absence of unnamed interactive nodes is a useful bounded result, not a complete accessibility audit.

## Findings and recommended sequence

### Medium — six generated table scrollports need a keyboard entry point

Actual Tab traversal missed these visible overflowing wrappers: `environments/index.html` table 0; `reference.html` tables 0–3; `techniques.html` table 0. Chrome automatically focused the overflowing `analyzers.html` and `limitations.html` wrappers despite their DOM `tabIndex=-1`; they are not counted as failures. Tables hidden in a closed homepage disclosure were excluded from this visible-table check.

- Observation: at a narrow viewport these six tables require horizontal scrolling, but their wrappers do not enter the measured keyboard tab sequence.
- Fix: have the existing restricted Markdown renderer emit a focusable, named table scrollport, using the authored homepage pattern. Preserve table text, native table structure, and layout.
- Dependency: coordinate with the renderer owner; add a focused generation test before the independent browser recheck.
- Falsification: the change has failed if a real Tab cycle at 390/320 px cannot reach each overflowing wrapper, its focus ring is not visible, or keyboard scrolling fails.
- Leading check: retain this browser regression check when a new Markdown table is added.

### Medium, outside this project repository — origin-level crawler policy is undeclared

The live origin returned 404 for `/robots.txt`, rather than a denial rule. This is a policy/discovery limitation, not evidence that the project is blocked. RFC 9309 places the file at the service root and treats it as crawler guidance rather than authorization. A future `/context-xray/robots.txt` cannot supply the origin's robots policy. Control of the user-site repository or a suitable custom domain is needed to change that policy. [RFC 9309](https://www.rfc-editor.org/info/rfc9309/)

The owner must choose any training policy; this audit does not choose it. Keep the purposes separate:

- **Search:** the origin exposed no robots rules in this check. OpenAI documents OAI-SearchBot for search. Perplexity documents PerplexityBot for search discovery. This does not establish either verified crawler's access or index inclusion.
- **Training:** GPTBot is a separate OpenAI training crawler. No training preference was observed at the origin; no preference is inferred from the project's license or search intent.
- **User-triggered browsing:** OpenAI says robots rules may not apply to ChatGPT-User requests; Perplexity similarly distinguishes Perplexity-User. No WAF logs, signed-agent verification, or user-agent spoofing matrix was used.

Sources, rechecked 2026-11-29: [OpenAI crawler documentation](https://developers.openai.com/api/docs/bots), [Perplexity crawler documentation](https://docs.perplexity.ai/docs/resources/perplexity-crawlers). The Perplexity source was independently checked by the GEO specialist.

Falsification/monitoring: after an authorized origin-level change, fetch the exact origin `/robots.txt`, inspect the matching groups, and separately verify real crawler requests in hosting logs where available. A project-subpath file alone does not close this action.

### Low — optional project discovery index

No project `llms.txt` is in the frozen build. The current llms.txt v2.1 community proposal, modified November 28, 2026, expressly supports a subpath file covering its descendants and suggests `rel="describedby"` for discovery. A compact `/context-xray/llms.txt` with accurate project limits and links is a reasonable optional addition. Its content should remain tied to the existing documentation. It is not an access policy or evidence that a named agent reads it. [llms.txt proposal](https://llmstxt.org/)

Dependency: generate the exact page URL inventory first. Test the file's H1, summary, links, content equivalence, actual served content type, and HTML discovery reference. The installed skill's current Lighthouse-oriented check probes **origin** `/llms.txt`; it will not validate a project-subpath addition. Do not label a project file as a passed live Lighthouse audit. No ranking, indexing, citation, or traffic effect is claimed.

### Not applicable — transactional agent protocols

No forms, checkout, agent runtime, or public API service was observed. Do not add WebMCP tools, OAuth metadata, UCP, or an invented API catalog merely to increase a score or denominator. The existing native links and disclosures serve this static documentation site. The current WebMCP document is a November 24, 2026 Draft Community Group Report, explicitly not a W3C Standard or Standards Track specification. [WebMCP draft](https://webmachinelearning.github.io/webmcp/)

No Content-Signal policy was observed. This audit does not choose a training policy or depend on stale claims about Content-Signal, ARD, or Web Bot Auth adoption. Those policies/proposals are not implemented or needed to complete this static-site fix.

## Reproduction and raw artifacts

1. `node .verification/seo/agentic_local_audit.cjs .verification/brand-site-20261129 .verification/seo/agentic-local-before.json`
2. Canonical launcher: `C:/Users/bagma/.codex/skills/seo/scripts/claude-seo run lighthouse_agentic.py https://sandeshbagmare.github.io/context-xray/ --strategy both --json`
3. Canonical launcher: `... run render_page.py https://sandeshbagmare.github.io/context-xray/ --mode auto --json`
4. Canonical launcher: `... run agentic_check.py https://sandeshbagmare.github.io/context-xray/ --json`
5. Canonical launcher: `... run agent_ux_check.py https://sandeshbagmare.github.io/context-xray/ --json`

Windows uses Git Bash to invoke that launcher. For steps 4–5 only, the command's process-local `PYTHONPATH` loaded `.verification/seo/rate_adapter/sitecustomize.py`, which spaces starts of upstream `safe_requests_get` calls by at least 1.05 seconds. It delegates every call to the original upstream function, preserving URL/SSRF/DNS validation. Installed files, request identities, credentials, sandbox flags, and target allowlists were not modified. The original process environment was restored afterward. There was no user-agent matrix.

Raw results: `.verification/seo/agentic-local-before.json`, `agentic-live-psi-before.json`, `agentic-live-render-before.json`, `agentic-live-check-before.json`, `agentic-live-ux-before.json` and their stderr companions. PowerShell-redirection files are UTF-16LE. Commands exited 0 for HTTP/UX checks; PSI's quota errors are retained. The automatic render selected raw HTML and did not launch a browser; the Agent-UX run emitted no sandbox warning. This report does not infer a sandbox status that its result did not expose.

**Status:** baseline complete; final-build re-audit pending the coordinator's frozen output.
