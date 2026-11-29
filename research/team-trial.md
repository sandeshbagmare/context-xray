# R05 native team trial

Date: 2026-11-29. Coordinator: teams. Task: reject or support the real architecture claim, "Reading all instruction files is enough to reconstruct exactly what reaches a model."

## Compared approaches

A: native delegated fact-checker with a structured brief (verdict, observed/inferred, sources, confidence, limitations, architect handoff). This adapts the evidence/artifact handoff patterns found in the inspected SDLC frameworks, without installing them.

B: native delegated researcher with a short open brief requesting findings, sources, date and confidence. Both had disjoint file ownership and no permission to install or write product code. Both inherited this project's general evidence requirements. This controls neither agent context nor skill exposure, so it is not a randomized test of prompt structure.

This compares the two compatible **native workflow designs**, not executable trials of Koroqe, OMC or another third-party framework. Those frameworks were not enabled because their runtime/configuration assumptions add unneeded effects for this project. No external framework can be credited with these results. B3A's requested leading-external-candidate runtime comparison was **not performed**: this is an evidence-backed native-fit deviation, not fulfillment of that external comparison. The source/security survey and native trial are the available evidence for this choice.

## Outputs and independent review

| Approach | Research artifact | Reviewer other than author | Rubric result |
|---|---|---|---:|
| A | [R05-A.md](trials/R05-A.md) | B: [R05-B-review.md](trials/R05-B-review.md) | 5/5 |
| B | [R05-B.md](trials/R05-B.md) | A: [R05-A-review.md](trials/R05-A-review.md) | 5/5 |

Each reviewer independently reopened central cited sources. Five binary criteria: evidence/confidence; observed/inferred distinction; current/historical API distinction; limitations; useful architect handoff. The scores are qualitative artifact checks on one task, not analyzer accuracy or statistical evidence of superiority. Original assignment prompts are preserved verbatim below; the recorded outputs and review fingerprints make this comparison auditable from repository files.

Both correctly rejected the universal claim. Both discovered current OpenCode documentation differs from historical transform APIs; this discovery was forwarded to the coordinator before architecture. A's historical pinned-source counterexample and B's current documentation are complementary. A reviewer added the caveat that a domain context hook exposes option overrides and later processing may still alter a request.

## Measured and unmeasured

Observed: two completed worker artifacts; two completed peer-review artifacts; no shared-file conflict among those outputs; no blocking central-claim defects found by these two peer reviews; both meet 5/5 rubric items. No elapsed-time, model-token, dollar, latency, or causal quality improvement was measured. External documentation review is not a live-session capture test. Reviewers share the same project's high-level context, so this is not a blind or independently replicated study.

Decision: retain concise role briefs with exact output paths, evidence requirements and separate review. Use expanded output contracts for risky handoffs when the task requires them; no evidence here justifies making every brief longer. All central state stays coordinator-owned. This is a practical fit decision under the user's requirements, not a cost-saving claim.

Sources: [native Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents.md), [Claude agent teams](https://code.claude.com/docs/en/agent-teams), and inspected instructions/code indexed in [R05](findings/R05.md). Retrieved 2026-11-29; confidence high for the local artifacts' existence and documentary findings, unknown for comparative efficiency.

## Original assignment briefs

A (`trial_structured`):

```text
R05 trial A: act fact-checker. Single claim to evaluate for this Context X-Ray project: 'Reading all instruction files is enough to reconstruct exactly what reaches a model.' Use official source https://code.claude.com/docs/en/hooks and real source https://github.com/anomalyco/opencode/blob/dev/packages/opencode/src/session/llm.ts (fallback official OpenCode plugin docs). Write ONLY C:/Users/bagma/Documents/context-xray/research/trials/R05-A.md. Output sections: verdict, observed vs inferred, exact supporting source URL and quote <=20 words per source, confidence retrieval date 2026-11-29, limitations, handoff to architect. Read actual sources; no code/install. This is a small native delegation trial compared with unstructured brief, no token/speed claims without measurement.
```

B (`trial_unstructured`):

```text
R05 trial B: Research for the Context X-Ray project whether reading all instruction files is enough to reconstruct exactly what reaches a model. Read official sources and actual source code. Write only C:/Users/bagma/Documents/context-xray/research/trials/R05-B.md with your findings, URLs, confidence and retrieval date 2026-11-29. No installs/product code.
```

Both used default full-history forks. They inherited the same builder task/evidence context and model configuration; no model override was requested. One artifact per arm is too small to infer comparative efficacy.

## Reviewed artifact fingerprints

SHA-256 observed with `Get-FileHash -Algorithm SHA256` on 2026-11-29 after the peer reviews; these immutable candidate identities refer to file bytes, including encoding and line endings:

| Artifact | SHA-256 |
|---|---|
| R05-A.md | E6999D482A4373DCF9EEE19C1CD7594903D314C56A2DA6111F3DC9734D1CECB1 |
| R05-B.md | 6775C4B3E18E768B41995E7DA840986836F214C47FD1DDD5A449282D94C97054 |
| R05-A-review.md | B4408A647FF7036E471DCD05A9F9DF13E4FF109E69AE001F84E40B7763899611 |
| R05-B-review.md | D2FC65E257EEEA445EFE2693ED10DE0E9F371C36BBE40B2F09C80CDF13C3F0A4 |
