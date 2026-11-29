# Exploration report

Date: 2026-11-29. Research is a dated, bounded survey. It cannot establish that every public project exists in this reference or that nothing new will appear. The literal universal-completeness requirement remains unproven. No source code from surveyed projects was copied or installed.

Nine coordinated research roles and focused source readers examined official host documentation, public declarations and implementations, papers, engineering accounts and issue trackers. Queries, dates, confidence and disagreements are in the ledgers below. The [independent final scoped sweep](../research/findings/R08.md) ran four additional host queries after incorporating current Claude Mods and Codex diagnostics and found no new architecture branch. This closes the architecture research gate for the bounded product, not universal ecosystem research.

| Area | Evidence ledger | Independent review |
|---|---|---|
| Claude and Codex | [R01](../research/findings/R01.md), [Claude Mods](../research/findings/R01-claude.md) | [R08](../research/findings/R08.md) |
| OpenCode/Cursor/Copilot | [R02](../research/findings/R02.md) | [R08](../research/findings/R08.md) |
| Techniques and semantic evaluation | [R03](../research/findings/R03.md) | [review](../research/reviews/R03-standards.md) |
| Existing tools | [R04](../research/findings/R04.md), [observability](../research/findings/R04-observability.md), [evaluation](../research/findings/R04-eval.md) | [review](../research/findings/R04-review.md) |
| SDLC role setup | [R05](../research/findings/R05.md), [trial](../research/team-trial.md), [roles](../research/roles.md) | [review](../research/reviews/R05.md) |
| Python standards | [R06](../research/findings/R06.md) | [review](../research/reviews/R06-teams.md) |
| Safety/privacy | [R07](../research/findings/R07.md) | [review](../research/reviews/R07-R09.md) |
| Packaging/publication | [R09](../research/findings/R09.md) | [review](../research/reviews/R07-R09.md) |

## Host capability matrix

| Host | Verified source-level mechanism | Shipped Python path | Runtime evidence |
|---|---|---|---|
| Codex | prompt-input projects input only; opt-in rollout trace and client provider requests | import explicit request, inventory, portable skills | local 0.172.0 scripted-provider CLI session observed one POST, four input items, eight tools; no actual model ran |
| Claude Code | rich Mods prompt/skill/session/tool surfaces; engine HTTP access depends on version and organizational guard | import explicit request/export, inventory, portable plugin skills; native JS mods not implemented | local CLI version 2.1.332; no live mod equivalence test |
| OpenCode | V2 context/native HTTP/experimental WS hooks, later transformations matter | import explicit request, inventory, portable skills; native TS registration not implemented | documentation/source only |
| Cursor | prompt/attachment and tool lifecycle events, rules and skills | inventory and explicit request import; events remain partial | documentation/source only |
| Copilot VS Code | native Chat Debug View, source-level prompt/raw-request exports | explicit raw request import; multi-call export rejected unless explicitly split | documentation/source only; no CLI/cloud equivalence claim |

Capture of a client body cannot reveal provider-added tool prompts or unresolved server-side history. Transcript rows, prompt projections and file inventory therefore remain separate observation classes. Bytes/4 is merely a fallback text estimate; real tokenizer/provider usage and dollar cost require separate evidence. Position effects and compression gains are task/model dependent. Broad semantic drift/routing judgments remain experimental until independently labeled and evaluated.

## Choices and unresolved gates

Use native role-based delegation and disjoint files; do not install unneeded SDLC hook frameworks. The actual leading-compatible trial compared two native handoff approaches; no external runtime comparison or speed/token gain was measured. Use typed Python, src layout, stdlib unittest, installed Ruff and strict mypy, plus a conventional packaging backend. Follow the [architecture](architecture.md) and [implementation plan](plan.md).

Open requirements include real-session tests for other hosts, robust model-graded semantic validation, representative production accuracy and quality experiments, measured provider savings, exhaustive public coverage, and public deployment. These must remain visible in the final report rather than being transformed into success claims by synthetic tests. Publication preflight found direct networking denied and no usable captured GCM credential; no remote mutation was attempted.
