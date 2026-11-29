# R05 adjacent source inspection A

Retrieved: 2026-11-29. Reviewer: trial_structured. Scope: four named orchestration candidates; actual instructions or executable configuration/script, license, and issue listing. No software installed or run. Confidence is high for the displayed text only; runtime compatibility, overall security, and maturity are unverified. This is a bounded queue closure, not ecosystem saturation.

## danielrahman/claude-orchestrate-skill

Actual [orchestrate skill](https://raw.githubusercontent.com/danielrahman/claude-orchestrate-skill/main/skills/orchestrate/SKILL.md) inspected. It defines nonoverlapping ownership lanes, a lane ledger, independent verifier then leader review, explicit worker/model routing, and user-approved integration. Those instructions corroborate the useful role/ownership handoffs already chosen here. Its no-direct-work leader rule, required external worker surfaces, fixed model choices, and stop/escalation rules do not fit this run unchanged. These are source observations, not evidence that the workflow improves outcomes. Confidence high.

[License](https://raw.githubusercontent.com/danielrahman/claude-orchestrate-skill/main/LICENSE): MIT, copyright Daniel Rahman 2026. [Issue listing](https://github.com/danielrahman/claude-orchestrate-skill/issues) displayed one open item about an external ranking profile, offering no useful runtime reliability evidence. No installer or hook execution was needed to read the skill; the complete repository was not audited.

## mguttmann/claude-team-hierarchy

Actual [skill](https://raw.githubusercontent.com/mguttmann/claude-team-hierarchy/main/skills/team-orchestration/SKILL.md), [hook registration](https://raw.githubusercontent.com/mguttmann/claude-team-hierarchy/main/hooks/hooks.json), and [enforce-opus.sh](https://raw.githubusercontent.com/mguttmann/claude-team-hierarchy/main/hooks/enforce-opus.sh) inspected. The skill prescribes five delegation levels and separate authors/reviewers. The Bash hook checks explicit model names, allows absent models, and fails open if `jq` is missing. Thus its own source correctly limits what is enforced. Fixed Opus routing and Claude-specific hook JSON do not match our native tool contract; deep hierarchy adds no demonstrated benefit for this project. Confidence high for source behavior, untested execution.

[License](https://raw.githubusercontent.com/mguttmann/claude-team-hierarchy/main/LICENSE): MIT, contributors 2026. [Issue listing](https://github.com/mguttmann/claude-team-hierarchy/issues) showed no open matches. That is neither proof of stability nor a security result. Windows wrapper and all reference files were not audited; no enablement recommended.

## yonatangross/orchestkit

Actual [implementation skill](https://raw.githubusercontent.com/yonatangross/orchestkit/main/src/skills/implement/SKILL.md) and large [hook registry](https://raw.githubusercontent.com/yonatangross/orchestkit/main/src/hooks/hooks.json) inspected. The skill combines resumable phase JSON, capability probing, role fan-out, and review stages; it declares MCP/network requirements. The registry includes context loaders, output transformations, and webhook-forwarder registrations. Registrations alone establish neither network destinations nor default data transmission: those implementations were not audited, so no privacy assurance is made. Existing file-based phase state already supplies the relevant architectural idea without enabling this extra runtime. Confidence high for text, no execution.

[License](https://raw.githubusercontent.com/yonatangross/orchestkit/main/LICENSE): MIT, contributors 2026. [Issue listing](https://github.com/yonatangross/orchestkit/issues) and [closed issue 4683](https://github.com/yonatangross/orchestkit/issues/4683) inspected. That issue records version-specific hook-delivery failures, follow-up fixes, and live probes. It is evidence for testing actual context delivery rather than trusting a manifest; it is not evidence that current releases retain the defect. Cached raw skill/registry dates differ from the current repository view, so counts/API promises are not adopted.

## haowjy/orchestrate

Actual [supervisor skill](https://raw.githubusercontent.com/haowjy/orchestrate/main/skills/orchestrate/SKILL.md), [manifest](https://raw.githubusercontent.com/haowjy/orchestrate/main/MANIFEST.toml), and [sync.sh](https://raw.githubusercontent.com/haowjy/orchestrate/main/sync.sh) inspected. It composes model, selected skills, prompt, and context files, and stores run indexes. The sync script copies skills/agents into host directories; optional hooks modify Cursor/OpenCode configuration. It has conflict controls but still requires repository writes and shell tooling. Its broad Bash runner was not audited end to end; adopting it would replace native delegation without a measured gain. Confidence high for visible script/instructions, runtime unverified.

[License](https://raw.githubusercontent.com/haowjy/orchestrate/main/LICENSE): MIT, Jimmy Yao 2025. [Issue listing](https://github.com/haowjy/orchestrate/issues) displayed no open matches. The source is a candidate for a future explicit mixed-harness workflow, not evidence of validated model routing quality. No runner or platform hook was enabled.

## Architecture decision impact

No change to the builder architecture is justified by this bounded review. Retain native role agents, explicit file ownership, durable per-task artifacts, a coordinator-owned ledger, and independent verification. The additional useful release check is concrete: where a skill or hook claims to load context, verify delivery on the targeted host/version and retain the event/schema evidence. This is a project decision inferred from the inspected instructions and documented issue history, not a universal performance claim. Existing source-security inspection remains necessary before any future installation.

## Access and retrieval log

Opened four GitHub repository roots, four issue lists, four raw licenses, and the exact source links above. GitHub directory requests for mguttmann hooks, OrchestKit hooks, and haowjy hooks returned restricted-URL errors. Raw guessed haowjy `hooks/hooks.json` returned 404; `sync.sh` and the actual skill were then inspected instead. Initial URL-based `click` calls could not resolve; direct opens succeeded. No claim is based on a failed access. No new search queries, runtime probes, timing, token, cost, or quality measurements were performed in this adjacent task.

## Independent check of B

Reviewer: trial_structured, 2026-11-29. Read all of `R05-adjacent-B.md`; independently opened only the consequential [Talos handoff validator](https://raw.githubusercontent.com/evolplus/talos/main/hooks/plan-update-validator.cjs). Confidence high for displayed source, no execution. Lines 13-40 and 78-94 support the described distributed-contract and shared-role-list ideas. No architecture-changing defect found.

One precision correction is required before treating B as fully verified: its statement that physical-worktree roles "need artifact manifests" must distinguish desired policy from this hook's enforcement. Lines 343-368 warn and allow missing/empty manifests; comments assign teardown enforcement to other guards, which I did not inspect. Schema presence/type checks also do not authenticate a role's real-world identity. This does not change the native-team recommendation.

The remaining three candidates were reviewed only for overclaim in B's text, not independently fetched. B labels limits and avoids security/performance certification appropriately. Its details about those repositories remain pending wider independent source verification. No broad search, software execution, or timing/token claim was added.
