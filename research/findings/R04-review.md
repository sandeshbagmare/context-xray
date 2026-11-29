# R04 independent review

Reviewer: catalogue_observability. Reviewed: 2026-11-29. Scope: R04.md and a bounded sample of R04-eval.md. The reviewer authored R04-observability.md, so this review **does not independently verify that subreport**. No central task status changed. Sources were re-opened independently; no software installed or executed.

## Corrections requested

1. **Factual precision — Context7 “only” is incorrect.** R04.md's “Source drift observed” paragraph says the fetched `packages/cli/src/types.ts` exposes “only documentation search/context response types.” The freshly opened [actual types source](https://raw.githubusercontent.com/upstash/context7/master/packages/cli/src/types.ts) begins with `SkillFile { path: string; content: string }`. More fundamentally, a partial types module is not evidence for the command surface of a CLI. Replace the subsection with: “The indexed skill described command support that this partial source inspection did not establish. CLI compatibility remains unverified; inspect its command registration and release version before printing setup commands.” Do not present this comparison as observed source drift. Confidence high, direct source inspection.
2. **Unsupported comparative — “Closest prior art.”** The context-mode row calls it the closest prior art, but the survey explicitly says coverage is incomplete and other rows offer context inspection. Replace with “Relevant prior art for reducing tool-output exposure.” No empirical closeness ranking exists. Confidence high, internal evidence consistency.
3. **Overgeneralization — hook cost.** Architecture implication 5 says “Prior art demonstrates hooks incur additional prompts.” What was actually observed is that **context-mode's injected prompts/tool definitions carry a fixed prompt cost**, and a reported retention problem can slow that implementation's UserPromptSubmit hook. A local hook that emits no model context need not incur model tokens. Reword to attribute costs to that implementation and retain the proposed zero-default-hook choice as a project decision pending measurement. Sources: [context-mode mechanism and fixed-cost statement](https://github.com/mksglu/context-mode/blob/main/docs/how-it-works.md), [reported context.db/latency issue](https://github.com/mksglu/context-mode/issues/1424). Confidence high for distinction; no latency reproduction.

## Source durability improvements

- The context-mode issue description is supported by [direct issue 1424](https://github.com/mksglu/context-mode/issues/1424); link there instead of a moving issue listing. Opened body reports its exact versions, cold/warm cache behavior, and later correction to an earlier reuse interpretation. R04 does not repeat the retracted interpretation, which is good. Confidence high for issue contents, medium for unreplicated reported measurements.
- Repomix security statement is supported in [v1.19.0 release notes](https://github.com/yamadashy/repomix/releases/tag/v1.19.0): project configuration could disable secret scans for MCP packing; the current fix always runs them. Use a release permalink rather than the releases index when publishing. Do not infer that a secret scan itself establishes a secure filesystem boundary. Confidence high for release-note observation; no vulnerability test.
- Pin raw source links to fetched commit IDs before code reuse or claiming version-specific compatibility. Moving branches and retrieval dates preserve an audit lead but not byte-identical reproduction.

## Independently rechecked and supported

- [ai-context-inspector CLI source](https://raw.githubusercontent.com/cocaxcode/ai-context-inspector/master/src/cli.ts) contains `--include-user`, `--no-introspect`, MCP startup and import/export/secret options. Source reading supports the row's narrow interface claim. No capture or security certification follows.
- [LLMLingua compressor source](https://raw.githubusercontent.com/microsoft/LLMLingua/main/llmlingua/prompt_compressor.py) loads Transformers models and initializes `trust_remote_code` to True when omitted from model configuration. The default-loader warning is supported. It does not mean every model necessarily executes remote code.
- [Context7 API guide](https://raw.githubusercontent.com/upstash/context7/master/docs/api-guide.mdx), “Use Specific Versions,” explicitly documents fallback from an unavailable numeric version and JSON version metadata/text version note. The corresponding R04 row is supported; the initial absence of the literal word “fallback” in a text search was not contrary evidence.
- [Vercel skills registry](https://raw.githubusercontent.com/vercel-labs/skills/main/src/agents.ts) distinguishes agent/project/global paths and environment variables. Directory-based installed detection is visible; this cannot establish a process is running.
- [skill-ci rules](https://raw.githubusercontent.com/zhengqiuyang/skill-ci/main/src/skill_ci/rules.py) contains SequenceMatcher and token Jaccard policy constants. R04 appropriately labels these as surrogates rather than measured real-model dispatch.
- Sampled R04-eval claims: [Promptfoo equality handler](https://raw.githubusercontent.com/promptfoo/promptfoo/main/src/assertions/equals.ts) supports JSON parse/inverse behavior, optional normalization, pass/score/reason; [DeepEval GEval](https://raw.githubusercontent.com/confident-ai/deepeval/main/deepeval/metrics/g_eval/g_eval.py) initializes native usage/cost to zero and custom-model fields to None. No factual correction found in these sampled claims. Broader eval factual review is separately recorded by eval_fact_review.

## Requirement coverage and limits

R04 usefully separates inference, observation, vendor claims, and unverified runtime compatibility. It names concrete competing implementations, potential dependencies, source-reading targets and issue failures. Most rows do **not** yet meet the user's full B1 requirement for independent sources of different kinds or recorded local experiments; the file admits that. Treat these as a research catalogue, not already-cleared product recommendations. Experimental product claims still need experiments and fresh fact-checking.

The report expressly states new projects were still being found. It therefore does **not** satisfy B3's final no-new-information sweep and must not be used as evidence that exhaustive research is complete. The finite source map is valuable, but the coordinator must record any remaining search gaps and support boundaries honestly. No recommendation to bypass those gates is made by this review.

License review was sampled, not comprehensive. No listed unverified license should silently become a permissive license in published docs. No new license error found within this bounded review.

## Retrieval log

Direct opens: ai-context-inspector cli.ts; LLMLingua prompt_compressor.py; Context7 types.ts and api-guide.mdx; context-mode issue 1424 and how-it-works.md; Vercel agents.ts; skill-ci rules.py; Repomix releases; DeepEval GEval; Promptfoo equals.ts.

Find queries within opened sources: `fallback`, `version`, `canonical`, `secret`, `fixed`.

Review outcome: three concrete wording corrections requested; no wholesale factual rejection. This is a bounded independent factual review, not a completeness, security, code-quality, performance, or compatibility certification.
