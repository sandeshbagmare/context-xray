# R05 adjacent source inspection B

Retrieved: 2026-11-29. Author: `trial_unstructured`. Scope: four named candidate repositories, actual selected runtime/skill/installer files, license files, and public open-issue listings. No code was installed or executed. These are bounded source observations, not an independent security certification or measured efficacy comparison. Project-specific contracts have code plus maintainer documentation, not independent third-party validation; do not publish performance claims from this record.

## ghiaog123/ai-native-sdlc

- **Inspected:** [artifact-gate.sh](https://raw.githubusercontent.com/ghiaog123/ai-native-sdlc/main/plugins/ai-sdlc/hooks/artifact-gate.sh), executable Bash/Python hook; [repository documentation](https://github.com/ghiaog123/ai-native-sdlc); [MIT license](https://raw.githubusercontent.com/ghiaog123/ai-native-sdlc/main/LICENSE); [issues](https://github.com/ghiaog123/ai-native-sdlc/issues).
- **Observed mechanism, confidence high for inspected source:** a pre-tool gate parses file/patch targets, resolves paths, looks for committed active plans, and checks their declared paths. Fast-path declarations and sensitive-path policy are read from Git HEAD. The hook has explicit opt-out/no-project early exits, exempts many documentation/test paths, and allows unknown non-patch payloads. It is a workflow gate, not evidence of general filesystem isolation.
- **Relevant idea:** anchor governance to committed policy so an uncommitted policy edit cannot silently remove a fast-path constraint. Keep that distinction when analyzing instruction drift across workflow stages. This is an inference, confidence medium; no bypass test was run.
- **Fit:** its documented human handoff gates conflict with this builder's explicitly unattended procedure. Borrow the provenance idea, not its full workflow. Public open-issue listing showed zero results at retrieval; this says nothing about defect absence or maintenance quality.

## evolplus/talos

- **Inspected:** [hook registration](https://raw.githubusercontent.com/evolplus/talos/main/hooks/hooks.json), [plan-update-validator.cjs](https://raw.githubusercontent.com/evolplus/talos/main/hooks/plan-update-validator.cjs), [repository documentation](https://github.com/evolplus/talos), [Apache-2.0 license](https://raw.githubusercontent.com/evolplus/talos/main/LICENSE), [issues](https://github.com/evolplus/talos/issues).
- **Observed mechanism, confidence high for inspected source:** many lifecycle hooks run Node scripts. Its JSON handoff validator specifies task identity, role, timestamps, tracks and permitted state transitions; selected transitions are assigned to QA or deployment roles. Policy comments require artifact manifests for physical worktree roles, but this validator warns and allows a missing manifest. Comments assign later enforcement to other guards that were not inspected here. Comments also document why simultaneously installed hook versions must accept a compatible handoff contract and why a role list should come from one definition.
- **Relevant idea:** compatibility of *all* concurrently active validators matters. Two individually plausible rule sets can make a handoff impossible. This is directly relevant to cross-file/cross-stage contradiction fixtures. Source comments identify this problem, but reported historical bug counts and recovery outcomes were not independently checked and should not ship as facts.
- **Fit:** retain a single owner for central state and version the handoff schema; do not introduce this hook suite without measured benefit and broader dependency/security inspection. Open-issue listing showed one item, a directory-listing suggestion, not a reported runtime defect. Repository directory views for hooks/scripts were restricted by the fetch tool; raw files above loaded successfully.

## nguyenhuuca/agentic-sdlc

- **Inspected:** [CLI entry](https://raw.githubusercontent.com/nguyenhuuca/agentic-sdlc/main/bin/agentic-sdlc.mjs), [CLI implementation](https://raw.githubusercontent.com/nguyenhuuca/agentic-sdlc/main/lib/cli.mjs), [installer implementation](https://raw.githubusercontent.com/nguyenhuuca/agentic-sdlc/main/lib/install.mjs), [package metadata](https://raw.githubusercontent.com/nguyenhuuca/agentic-sdlc/main/package.json), [repository documentation](https://github.com/nguyenhuuca/agentic-sdlc), [MIT license](https://raw.githubusercontent.com/nguyenhuuca/agentic-sdlc/main/LICENSE), [issues](https://github.com/nguyenhuuca/agentic-sdlc/issues).
- **Observed mechanism, confidence high for source, not runtime:** separate plan/apply operations; dry-run returns before apply; application otherwise needs a confirmation or explicit CLI flag. Installer hashes shipped text, preserves changed existing files via adjacent proposed files, merges selected settings, and tracks installed content in a manifest. It detects stack packs and optionally renders workflow templates.
- **Relevant idea:** provenance-aware updates preserve customization; reviewable file proposals are preferable to silent overwrites. The current observed package metadata says `0.2.0` while the rendered repository README says `0.1.0`: a small concrete documentation/version-drift candidate, confidence medium because mutable pages can be fetched at different revisions. Do not assert an actual release defect without pinning both revisions.
- **Fit:** no need to replace native delegation. This is primarily a Claude-oriented installed workflow with payloads still requiring inspection before use. Public open-issue listing showed zero results. No behavior was tested on Windows or this project.

## gh-slee/agentic-sdlc

- **Inspected:** [adoption-review skill](https://raw.githubusercontent.com/gh-slee/agentic-sdlc/main/.agents/skills/sdlc-adopt-review/SKILL.md), [adopt.py](https://raw.githubusercontent.com/gh-slee/agentic-sdlc/main/scripts/adopt.py), [repository documentation](https://github.com/gh-slee/agentic-sdlc), [Apache-2.0 license](https://raw.githubusercontent.com/gh-slee/agentic-sdlc/main/LICENSE), [issues](https://github.com/gh-slee/agentic-sdlc/issues).
- **Observed mechanism, confidence high for inspected source:** read-only discovery selects tracked policy paths and records revision/hashes. Application rechecks a reviewed plan, rejects conflicting existing bytes and stale evidence, journals pending work, then writes only new files. The inspected write routine uses directory descriptors and no-follow flags. Semantic judgment stays in the current agent session; structure validation does not pretend to prove semantics.
- **Relevant idea:** bind proposed changes to both content hashes and a reviewed plan, revalidate immediately before apply, and make interrupted application recoverable. Keep evidence text untrusted and separate a schema pass from factual approval. These reinforce the existing native role workflow and safe-change boundary.
- **Fit:** source documentation explicitly limits its tested tool platforms to macOS/Linux. Do not install its POSIX-oriented writer into this Windows build. Its role contracts describe responsibilities rather than automatically spawning agents. Public open-issue listing showed zero results, not proof of maturity.

## Architecture decision

**No replacement of the native builder-team architecture is justified by these four candidates.** Confidence: medium, a project-specific judgment rather than an ecosystem ranking. Keep concise role contracts, file ownership, separate independent reviews, and coordinator-only central state updates. Add three research/test angles: conflicting validator schemas, governance revisions versus working-tree text, and stale reviewed-plan/application recovery. These are small refinements that the current design can accommodate without an installed orchestration framework.

No claim of universal saturation follows: the named four-candidate queue was inspected, not every public SDLC project. No security assurance, token savings, latency benefit, or third-party execution trial was measured. A source-reading result needs an independent reviewer before its task becomes verified.

## Retrieval audit

Directly opened each named repository, each linked raw source above, each license, and each `/issues` page. Sources were processed in small sequential batches. No search query was needed because the queue specified exact repositories. Live directory views for Talos returned restricted-URL failures; raw source provided a documented alternative. No private credentials or external model services were used.

## Independent check of A

Reviewer: `trial_unstructured`, 2026-11-29; reviewed `research/trials/R05-adjacent-A.md`, authored by `trial_structured`.

I independently opened the consequential [mguttmann enforce-opus hook](https://raw.githubusercontent.com/mguttmann/claude-team-hierarchy/main/hooks/enforce-opus.sh). Its executable branches allow dispatch when `jq` is unavailable, allow an empty model field, and otherwise require a delimited case-insensitive `opus` token. A accurately describes the enforcement limits. Confidence high for this inspected source, no execution performed.

The remaining text consistently labels source observations, mutable/cached-page uncertainty, uninspected runner/privacy surfaces, and absent efficacy measurements. I found no material overclaim requiring correction in that read-through. Its decision to keep native delegation is framed as a project judgment, not a measured ranking. The requirement to test actual context delivery before trusting a manifest is a reasonable limited inference, but I did not independently reopen the OrchestKit issue or validate its historical probes in this final check.

Review scope is therefore one independently verified source claim plus an overclaim scan of the full artifact. It does not certify all linked sources, licenses, complete dependency trees, installation safety, or current host compatibility; it is not a new ecosystem sweep.

### Response to independent review of B

2026-11-29: reviewer A identified that the Talos manifest sentence conflated policy with enforcement. Corrected it to state that the inspected validator warns and allows missing manifests; any later enforcement by separate guards remains uninspected. This narrows the source claim and leaves the architecture decision unchanged.
