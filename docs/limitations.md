# What an audit can establish

Context X-Ray Audit inspects available text and records its observation boundary. A useful report can still be incomplete. Treat its evidence and limitations as part of every finding.

| Observation | It supports | It cannot establish by itself |
|---|---|---|
| Candidate instruction inventory | These supported files exist and contain this text | That a host loaded them, their effective precedence, or their per-call context cost |
| Partial trace or debug projection | These event fields or projected messages were observed | The full request, all tools, history after compaction, or later transformations |
| Imported client request | These fields were present in the supplied client artifact | Hidden provider prompts, unresolved server history, omitted media, or provider-final model input |

JSON pointers identify positions in an imported request. They do not prove that a passage came from a particular original file. A transcript is a history artifact; adding every row's size does not measure one current request. Stateful or incremental transports need earlier state to reconstruct their client-side request. Preserve per-call boundaries rather than merging an export's calls into one context.

The [Codex agent-loop explanation](https://openai.com/index/unrolling-the-codex-agent-loop/) and current [Codex client source](https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/src/client.rs) support the client/provider and stateful-transport distinctions (retrieved 2026-11-29, high confidence for the described boundaries; moving source is version sensitive). Host-specific evidence and runtime gaps are in the [environment guides](environments/index.md).

## Counts, findings, and edits

The default text count is `utf8_bytes_div4_ceiling`: an estimate from UTF-8 bytes, not a provider tokenizer or bill. Unavailable images, audio, and other nontext data have unknown cost. Provider usage, prices, dollar savings, and downstream quality stay unknown without corresponding evidence. Zero local model calls does not prove net savings after a host loads skill descriptions or runs a review.

Semantic contradiction, routing, prompt-quality, and stale-reference findings are review candidates. Confidence describes evidence strength, not a calibrated probability. Quotation, conditional scope, role precedence, local exceptions, and an absent intent baseline can defeat a simple pattern. Exact-label synthetic evaluation measures that dataset and label definition; it does not establish production semantic accuracy. Read the [analyzer guide](analyzers.md) and [techniques reference](techniques.md).

Optional external semantic review receives full selected captured segments and supplied finding evidence; it may find issues missed locally. New observations must quote selected text with matching hashes. Intent drift requires an explicit intent baseline. Unknown declared cost and usage stay null. Import validates the exchange, not a model's reasoning, billing, truth or general accuracy, and grants no edit authority. See the [exchange format](analyzers.md#optional-external-semantic-review).

The documentation gate checks exact public-file hashes against a manifest bound to a separately authored review record. It detects unreviewed content drift, including appended claims; independent source review establishes truth. It cannot authenticate reviewer identities, assess every prose claim automatically, or establish that a formerly inspected source is still current. See [the refresh process](updating.md).

Only the eligible repeated-instruction edits described in the report can be considered for application. The separate `apply` operation requires explicit selections and current-file validation. Other optimization suggestions require manual judgment. Backups and preflight checks reduce risk; they do not provide a platform-wide race guarantee or an atomic transaction across every file. Captured request artifacts are evidence, not edit authority.

## Coverage and validation gaps

This is a dated, bounded catalogue. It does not claim that every context tool, paper, host feature, or public repository has been discovered. Most host extension contracts were researched through documentation and source; they have not all been exercised in live sessions. The recorded Codex 0.172.0 loopback probe observed a client request using a scripted receiver; no real model ran, and its scripted usage is not billing or accuracy evidence. Claude Code 2.1.332 was identified locally, but a native mod equivalence test remains unperformed. OpenCode, Cursor, and Copilot runtime coverage remains unverified.

The shipped path is portable instructions plus explicit import. It does not register the native Claude Mods or OpenCode TypeScript capture surfaces. Public GitHub publication and Pages delivery require separate observed checks; a prepared local site is not a deployed site. Representative real-world accuracy, paired downstream quality experiments, and measured provider savings remain open.

Updated 2026-11-29. The [evidence registry](evidence.json) records E-BOUNDARY, E-COUNTING, E-SEMANTIC, E-REGRESSION, E-SKILLS, E-SAFETY, and E-PACKAGING with sources, dates, and confidence. The [capability registry](capabilities.json) records C-INVENTORY, C-REQUEST, C-HOST-NATIVE, C-APPLY, C-SEMANTIC, C-SAVINGS, C-REGRESSION, C-EVALUATION, C-SITE, and C-CATALOGUE separately from these general limits.
