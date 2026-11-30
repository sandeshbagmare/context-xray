# Pinned Claude SEO installation verification

Observed: 2026-11-29. Source: `AgriciDaniel/claude-seo`, revision `5d7d85ef32ade08dd4265cb678af8357ca6e6098`, version **2.6.3**.

## Result

All **29 core skills** are present under the local Codex skill directory. The main `seo` folder includes the shared scripts, schema templates, deterministic data, references, inert hook sources and agent definitions needed by the installed instructions. Optional extension source assets are present; no optional extension installer, paid API integration or MCP service was activated by this verifier.

The independent file comparison covers **356 installed source/local-note files**:

- **273** are byte-identical to the pinned archive, including executable code, requirements and the runtime launcher.
- **82** differ only by the documented Markdown support-path substitutions and local Codex usage paragraph.
- **1** is the local `CODEX-COMPATIBILITY.md` usage note.
- All **269 required core skill/support source paths** are present; **0** missing files, **0** unexplained changes and **0** unexpected source files.

The per-file source and installed SHA-256 values, sizes and classifications are in [`installation-manifest.json`](installation-manifest.json). Runtime-generated virtual environments, browser binaries, `__pycache__` and state/lock files are excluded from the upstream-source comparison.

The downloaded pinned archive has SHA-256 `2777aba020b5252111b1296f7df408c99b2e0e1706a63010f1985ed740e96cbc`.

## Runtime verification

The canonical launcher doctor returned exit **0** with:

```json
{"ready":true,"browser_ready":true,"mode":"manual","plugin_version":"2.6.3","python_version":"3.14","reasons":[]}
```

The runtime and launcher were inspected before use. The verified upstream runtime dispatches bundled tools through its managed environment and stores this manual installation's virtual environment and browser under the owned `seo` folder. No bundled Python script was invoked with a bare interpreter by this verifier. Browser readiness verifies installation, not field Core Web Vitals or a particular page's browser sandbox status; page-render findings report the latter separately. No browser security setting was changed.

Canonical Windows PowerShell usage:

```powershell
& 'C:/Program Files/Git/bin/bash.exe' 'C:/Users/bagma/.codex/skills/seo/scripts/claude-seo' doctor --json
& 'C:/Program Files/Git/bin/bash.exe' 'C:/Users/bagma/.codex/skills/seo/scripts/claude-seo' run render_page.py https://sandeshbagmare.github.io/context-xray/ --mode auto --json
```

The 29 skill definitions become available to client skill discovery on the next turn. Codex does not automatically register the upstream Claude Code Markdown agents or enforce its plugin hooks; this audit loads the owned agent definitions and delegates explicitly.

## Optional data checks

Read-only availability checks ran through the canonical launcher. Only boolean/tier summaries were retained here; no credential value was printed or written to this report.

| Source | Observed result | Audit consequence |
|---|---|---|
| Google API configuration | Tier -1; PSI, CrUX, CrUX History, GSC, Indexing and GA4 all unavailable; no configured sites | No authenticated Google field, indexation, search-performance or traffic data is claimed. Unauthenticated public measurements, if obtained by other specialists, are labeled separately. |
| Matomo | Tier 0; unavailable; no configuration directory; command exits 1 for missing configuration | No Matomo traffic or conversion claim. |
| Backlinks | Tier 0; Moz, Bing and Keywords Everywhere unavailable; Common Crawl and public backlink verification supported | Common Crawl is a public host/domain-level source; it cannot establish this GitHub project path's authority or backlinks. |
| Drift history | No database; 0 baselines and 0 comparisons | This run's immutable before build supplies the comparison baseline; no historical SEO trend is inferred. |

No sign-in flow, credential replacement, Search Console action, sitemap submission or external publication was performed. Sanitized availability/doctor evidence is under ignored `.verification/seo/`; the tracked manifest carries the relevant values.

## Action provenance and limits

This verifier first confirmed that the SEO destinations were absent, then downloaded the immutable source archive. While that download ran, another concurrent process created the 29 destination directories, the Codex compatibility note, shared support and a managed runtime setup. The verifier's subsequent install command stopped at its no-overwrite preflight **before** the native installer helper executed. It did not overwrite the new installation, kill the setup process or repeat setup. A later canonical doctor established readiness after the setup lock disappeared.

The active setup PID had exited before its parent process could be identified. Its initiating agent and exact install command remain unconfirmed in this verifier's evidence. The installed compatibility note asserts use of the native installer; that assertion is not substituted for a captured tool result. **The confirmed outcome is the independent completeness/hash verification and working canonical runtime above.** The compatibility note's `artifacts/seo/install` archival pointer is not the evidence location for this audit; use the linked tracked manifest and `.verification/seo/` packet.

No product code, documentation content, Git commit or public site was changed by this installation verifier. The source archive and raw verification evidence remain local. Reproduce source verification by applying the manifest's enumerated Markdown substitutions/local-note exclusion to each source file, then comparing the resulting bytes and SHA-256 against the corresponding installed file; every required path and every compared installed path is listed.
