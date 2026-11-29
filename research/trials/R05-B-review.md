# Independent review of R05 trial A

Reviewer: `trial_unstructured` (not the author of A).
Date: 2026-11-29.
Reviewed artifact: `research/trials/R05-A.md`.

## Verdict

No material defects found in the central claims. Confidence: high for this narrow documentary review. This does not verify any installed adapter or live session capture.

I independently opened [the pinned OpenCode v1.2.27 implementation](https://raw.githubusercontent.com/anomalyco/opencode/v1.2.27/packages/opencode/src/session/llm.ts). It constructs system content at lines 62–81, resolves tools at 141 and 245–252, includes message history at 213–221, and applies `ProviderTransform.message` in middleware at 226–230. This supports A's claim about that version; A correctly avoids asserting it is the current contract.

I independently opened and searched [Claude Code's official hook reference](https://code.claude.com/docs/en/hooks#add-context-for-claude). The quoted sentence is accurate. The reference states that injected context is inserted into the conversation for a subsequent model request. This is a counterexample to the universal instruction-files-only claim, without requiring a claim that every host behaves identically.

## Requested rubric

Scores describe whether the artifact meets each criterion, not comparative product quality or statistically measured superiority.

| Criterion | Score (0/1) | Reason |
|---|---:|---|
| Evidence and confidence | 1 | Direct official documentation and version-pinned implementation, each qualified. |
| Distinguishes observed and inferred | 1 | Explicit section separates documentary/source observations from inference. |
| Separates current and stale APIs | 1 | Historical version and failed development-path retrieval are disclosed. |
| Limitations | 1 | No live capture or installation claimed; cross-host corroboration is scoped. |
| Architect handoff | 1 | Explicit observation levels and request-boundary experiment requirement. |

Total: 5/5 for the specified rubric. No speed, token-cost or general efficacy conclusion follows from this single trial.

## Review limits

The requested development-path 404 was already independently observed during trial B; it is time-specific and may later change. I did not independently inspect the entire current OpenCode plugin API for this review, nor run either host. The review assesses the rejection of one universal claim and the quality of its handoff.
