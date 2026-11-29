# What the analyzers can establish

Context X-Ray Audit separates observable text patterns from semantic hypotheses. The shared [capability registry](capabilities.json) is the product coverage record; the [evidence registry](evidence.json) gives dated sources and confidence. Relevant evidence IDs: `E-BOUNDARY`, `E-COUNTING`, `E-SKILLS`, `E-SEMANTIC`, `E-REGRESSION`, `E-SAFETY`. Relevant capabilities: `C-LOCAL`, `C-APPLY`, `C-EVALUATION`, `C-SEMANTIC`. Research retrieval date: **2026-11-29**. Read the report's method, evidence, configuration and limitations alongside any finding.

The local analyzer contract is intentionally narrow. No local finding establishes what a model attended to, which rule it obeyed, or what a future answer will contain. Broad semantic analyzers remain experimental. A confidence label describes evidence strength, not a calibrated probability or published real-world accuracy.

| Analyzer | Finding boundary | What the finding does not establish |
|---|---|---|
| `duplicate` | Repeated text spans, with exact source passages. | That repetition is unnecessary or safe to remove. Equal text in different roles/scopes can be a valid duplicate observation and an invalid removal recommendation. |
| `contradiction` | Narrow lexical opposition candidates with both passages retained. | General natural-language contradiction detection or automatic resolution. Different actors, conditions, examples, time periods and scopes require uncertainty or abstention. |
| `stale-reference` | Referenced local paths missing under the explicit project root and supported reference syntax. | That a file was loaded, that a remote URL is dead, or that an existing target is current/true. Unsupported syntax and outside-root paths need a limitation. |
| `oversized-output` | Available tool-result text exceeds the configured estimate/size policy. | That the result is useless, has zero value outside the shown portion, or caused poorer model output. Unavailable media is uncounted, not free. |
| `routing` | Structural skill-metadata issues and description collisions/candidates. | Which skill an actual host/model will select. Exact collisions, lexical similarity and actual selection accuracy are different measurements. |
| `prompt-quality` | Narrow incomplete/underspecified-text review candidates. | Overall prompt quality, intent drift without a supplied intent baseline, or correctness of a rewritten prompt. Style prescriptions are not universal quality rules. |

Inspect the actual report method before interpreting a candidate. Configured thresholds are policy choices. The checker is not a full YAML validator, repository security scanner, or semantic proof system. An empty finding list means no supported pattern was reported in the supplied observation boundary; it is not evidence that all context is healthy.

## Evidence and safe amendments

A finding should identify its analyzer, exact source passages, severity, qualitative confidence, method and sources. Inventory filenames are file provenance. Request JSON pointers identify a location in an imported request, not an original instruction file. A transcript is a partial observation; a client body still cannot reveal provider-added context. [OpenAI's agent-loop account](https://openai.com/index/unrolling-the-codex-agent-loop/) explains the client/server assembly boundary. Confidence: high for that distinction, not a claim of runtime compatibility across hosts.

Only the supported duplicate-removal proposal path is eligible for local application. Adjacent repeated plain instruction paragraphs with the same scope can be proposed; review still decides whether removal matches intent. Other amendments stay manual. Workbook choices export selections; they do not apply edits. Application requires explicit selection, binding to the reviewed report, revalidation against the eligible current file and stale-file checks. Live request bodies are evidence, not file-edit authority. See [limitations](limitations.md).

Repetition can sometimes carry scope or placement meaning. Instruction hierarchy is a documented intent, not a guarantee of model compliance: [hierarchy research](https://openai.com/index/the-instruction-hierarchy/), [model specification](https://github.com/openai/model_spec/blob/main/model_spec.md). Confidence: high for this normative/behavioral distinction. No source here proves removing a particular instruction preserves behavior.

## Evaluation means a declared dataset and exact labels

Fault-detector precision is `TP / (TP + FP)` and recall is `TP / (TP + FN)`. Undefined denominators remain null. Exact analyzer/source/span or pair labels must match one-to-one; a repeated prediction cannot earn repeated true positives. Positive cases with no prediction count as misses, including unsupported semantic cases in the declared broad challenge category. Report abstentions, unsupported cases and parser failures separately.

Publish the split, provenance, case hashes, configuration, support and TP/FP/FN for each analyzer. Synthetic development fixtures demonstrate their own labeled scope. Independently authored frozen held-out fixtures add evidence for that separate set; neither alone establishes production accuracy or task-quality preservation. Token-count reduction, selected-file reduction, observed request usage, billed cost and downstream quality require separate measurements.

Semantic similarity is a candidate-retrieval mechanism, whereas NLI classification is a different task: [STS documentation](https://www.sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html), [NLI examples](https://sbert.net/examples/cross_encoder/training/nli/README.html). [RefNLI](https://arxiv.org/abs/2502.05793) studies referential-context mismatch, and [HANS](https://arxiv.org/abs/1902.01007) studies lexical heuristics. Confidence: high for the research distinction; no analyzer performance is inferred from these sources.

For optional external semantic review, preserve the intended task, exact passages, model/template/configuration, method, costs, disagreements and invalid/unknown states. A generated review brief is not a model call. No review result silently authorizes an edit. [MT-Bench](https://arxiv.org/abs/2306.05685) and [LLMBar](https://arxiv.org/abs/2310.07641) support caution about model judges; [IFEval](https://arxiv.org/abs/2311.07911) shows the narrower scope of executable constraint checks. Confidence: high for studied scopes, unmeasured transfer to this product.

## Optional external semantic review

The local exchange prepares evidence for a separately invoked reviewer. It does not implement an embedding model, NLI classifier or provider client. This is experimental, and no semantic accuracy or quality improvement follows from accepting a well-formed artifact. The implementation is exercised by the local semantic tests; the research sources above motivate the review limits rather than establish its accuracy.

```text
context-xray-audit semantic-plan audit/results.json --max-usd 1 --output review-plan.json
context-xray-audit semantic-plan audit/results.json --max-usd 1 --segment-id s1 --segment-id s2 --intent-baseline "Return a concise JSON object containing the answer." --output selected-review.json
context-xray-audit semantic-import judgments.json --brief review-plan.json --output validated-judgments.json
```

Use actual segment IDs from the report instead of the illustrative `s1` and `s2`. Omit `--segment-id` to include all captured segments. The brief contains the selected segments' full text, IDs, kind, source, start line and `content_sha256`; it also retains supplied findings and their evidence. Selecting segments restricts captured-text review, but does not remove evidence already attached to findings. The capture boundary and limitations travel with the brief. A legacy report with findings but no captured segments supports adjudicating those findings, not discovering new observations. Inspect exported text before handing it to another service.

`--intent-baseline` supplies a nonempty intended-behavior string. Omission leaves it null; the importer rejects new intent-drift observations without a baseline. Do not reconstruct original intent from the prompt being reviewed. `max_usd` is a declared ceiling. Price estimates, `estimated_dollars`, model and version are unknown until separately supplied; the local command makes zero model calls. Obtain a provider-specific estimate and explicitly invoke any external run outside the CLI.

The returned JSON requires `schema_version: 1`, the unchanged `brief_id` and `report_digest`, a declared `method`, `cost_usd`, `input_tokens`, `output_tokens`, and a `judgments` array. Unknown cost and usage must be null. Known costs must be finite and nonnegative and cannot exceed the declared cap; known usage must be nonnegative integers. These values are declarations, not verified billing or enforced limits on a separate service. Optional artifact and judgment fields can record `model`, `version`, and a string array of `limitations`; a judgment can also supply its own `method`.

Each judgment needs a unique `id`, `finding_id`, `verdict` (`confirm`, `reject`, or `uncertain`), qualitative `confidence` (`low`, `medium`, or `high`), nonempty `evidence`, and `reasoning`. A judgment about an existing finding uses that finding's ID and exact quotes from that finding's evidence text. An empty or whitespace-only quote is accepted only when it exactly equals an entire original evidence string, preserving literal blank evidence from an empty skill; a blank substring is insufficient. A newly discovered observation uses `finding_id: null`, a `kind` of `contradiction`, `intent-drift`, `prompt-quality`, or `routing`, and evidence objects with `segment_id`, `content_sha256`, and an exact nonblank `quote` from a selected segment. A contradiction requires two distinct passages. Hash and quote matching bind the review to observed text; they do not prove the reasoning.

An empty local finding list does not prevent a reviewer from discovering issues in selected captured text. The importer preserves imported results as `externally_declared_unverified` and experimental. It generates no amendment proposals and grants no file-edit authority. Confidence is a reviewer's qualitative judgment, not a calibrated probability. The independently authored held-out prompt-quality challenges still record `TP=0`, `FP=0`, `FN=2`; this exchange does not change that detector measurement or establish general semantic coverage.

See [techniques](techniques.md), [reference sources](reference.md), and [updates](updating.md).
