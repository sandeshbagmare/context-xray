# R03 independent standards/evaluation review

Reviewer: standards (author of R06, **not** author of R03). Independent read-only challenge-bank review also supplied by source_reader, which did not author R03. Date: **2026-11-29**. Files reviewed: `research/findings/R03.md`; no product code exists at this review stage. This review does not verify R06 or mark central tasks verified.

## Verdict

The bounded research conclusions are suitable architecture inputs. **The 40-row challenge bank is a design aid, not a labeled evaluation dataset or evidence of analyzer accuracy.** Resolve the high-priority contract and scoring gaps below before implementation/evaluation is called complete. No source checked in this review contradicted its corresponding bounded R03 claim; a full source audit was not performed.

## Required design/evaluation corrections

### EVAL-1 — Separate observation labels from action-safety labels (high)

C02 has identical text under different roles. That is a positive duplicate-text observation but can be a negative removal recommendation. C01 and C28 similarly need exact expected groups/pairs. One boolean per case would reward a detector that reports the wrong duplicate or skill pair.

**Correction:** fixtures declare exact expected finding identities: analyzer, source file, range convention, and paired source/range where applicable. Score one-to-one prediction/label matches; duplicate predictions do not each earn a true positive, and unmatched predictions count as false positives. Define whether three identical paragraphs produce one group or three pairs and use that definition consistently. Record `observed_duplicate` separately from `eligible_for_removal`; do not infer quality-preserving removal from bytes alone.

**Acceptance examples:** one expected pair plus a different predicted pair produces FP=1/FN=1; repeating an otherwise correct prediction produces at most TP=1; C02 is detected without generating an automatically accepted removal.

### EVAL-2 — Fix scope and abstention accounting (high)

The proposed lexical-opposition grammar is narrow, while C19/C20 are wider semantic/workflow contradictions. Restricting the reported denominator until these disappear could make a narrow pattern matcher look like a general contradiction analyzer.

**Correction:** publish the exact supported grammar and its metrics, plus a separate full contradiction-challenge recall and coverage table. In that full category, positive cases on which the analyzer abstains are misses, including C19/C20. Out-of-contract/unsupported status remains visible; it must not silently turn a positive into a true negative. Report parser errors, unsupported syntax, and abstentions separately from successful negative decisions. Keep undefined precision/recall denominators null. Report TP/FP/FN and support alongside fractions; four correct examples are not production validation.

**Acceptance examples:** an empty prediction list on a positive case adds FN=1; an all-negative set has undefined recall; zero predictions has undefined precision. No aggregate alone may hide a weak category. An unevaluated or only synthetic semantic analyzer remains visibly experimental.

### EVAL-3 — Freeze independently authored held-out fixtures (high)

C10's `Always`/`Never` repeated predicate and the rest of this public bank are already visible to implementers. They are development examples. Passing them after tuning does not constitute independent validation.

**Correction:** assign a test author who did not implement the analyzer to construct and freeze held-out cases before tuning. Publish split IDs, case hashes, configuration, author/provenance, label rationale, and adjudication history. Report development and held-out results separately. Add representative real-world records only with authorized provenance/redaction, and label synthetic performance as synthetic. Author/reviewer agreement on ambiguous labels should be recorded, not hidden behind numerical confidence.

**Acceptance:** the evaluation command can rerun fixed fixtures without a model/network call; a changed held-out case or threshold changes the dataset/config fingerprint and cannot reuse earlier metrics.

### EVAL-4 — Turn conditional prose examples into deterministic labels (high)

- C04's negative depends on an unspecified minimum-length policy; pin it and test below/equal/above boundaries.
- C15 needs an active opposite rule alongside the quoted bad example; a quotation by itself cannot test false pair construction.
- C26 says multiline YAML is valid only if supported. Declare parsing support first; unsupported valid syntax produces a parsing limitation, not an invalid-skill assertion.
- C33 only establishes CSV-header drift if the intended input's first row is explicitly the header row. Supply that baseline.
- C08 needs an actual percent-encoded Markdown path, fragment, and existing target fixture; C09 needs a concrete root boundary fixture.
- C21/C22 must identify the configured unit, counting method, encoding, and exact threshold. Missing media counts cannot be treated as zero.

**Correction:** publish concrete fixture files and complete per-case configuration/roles/intent. All seven proposed analyzers need positive and negative support of their own. Cases C36–C40 are useful integration/accounting/regression tests but do not substitute for classification labels for every analyzer.

### EVAL-5 — Add strict boundary and evidence-schema validation (high)

The research correctly asks for stable IDs, versions, exact spans, confidence and fingerprints. Implementation must make these enforceable rather than accepting arbitrary JSON that happens to have expected keys.

**Correction:** schema/version the imported capture, case dataset, findings and accepted-change records; validate object/list/scalar shapes, unique nonempty IDs, known analyzer IDs, nonnegative finite numeric values, ordered in-bounds ranges, distinct source identity, supported count methods, and required provenance fields. Reject booleans where a token integer is expected. A confidence category is not a calibrated probability. Define byte versus Unicode-codepoint versus line offsets, CRLF behavior, and normalization explicitly. A missing or malformed result cannot be scored as clean. Cache keys need analyzer/config/counting versions plus reference state, not just source bytes (C37/C38).

**Acceptance examples:** duplicate case IDs, unknown analyzer names, NaN/infinite costs, negative tokens, `true` as a token count, out-of-bounds passages, stale content hashes, invalid JSON, and wrong field types produce visible validation failures. Preserve literal source passages; matching normalized text must not rewrite evidence.

### EVAL-6 — Distinguish selected edits, potential savings and measured quality (medium)

The research explicitly makes this distinction; retain it in the implementation interfaces. It is easy for workbook rendering to collapse `not_measured` into zero or display a selected removal's predicted reduction as observed savings.

**Correction:** separate potential counted-text reduction, applied-file reduction, measured request-token reduction, billed cost, and quality-change status. Unknown provider usage/prices and unexecuted quality evaluation stay null/`not_measured`. Store actual baseline/after evaluator inputs and versions. A reference-format check passing cannot assert semantic equivalence. Applying a selected change still requires a current source hash and exact original-text check.

## Source spot checks

All retrievals below were performed on 2026-11-29. Confidence high for these bounded source observations. No model experiment or numeric plugin accuracy was measured.

1. [Lost in the Middle](https://arxiv.org/abs/2307.03172) identifies multi-document QA/key-value retrieval and positional sensitivity. [Chroma Context Rot](https://www.trychroma.com/research/context-rot) explicitly says its particular NIAH experiment showed no notable variation across eleven needle positions. These independent paper/engineering sources support R03 F01's refusal to assign a universal middle-position penalty.
2. [The Complexity Trap](https://arxiv.org/abs/2508.21433) describes a SWE-agent/SWE-bench Verified comparison with several model configurations and a later OpenHands probe. This supports F04's task/scaffold qualification. The paper's reported gains are not evidence of this plugin's gains.
3. [Agent Skills specification](https://agentskills.io/specification) requires YAML frontmatter and nonempty required metadata. It supports F07's distinction between format compliance and actual host behavior. A minimal ad hoc header regex cannot claim full specification validation without a declared syntax subset.
4. [Claude token-counting documentation](https://platform.claude.com/docs/en/build-with-claude/token-counting) calls counting an estimate and distinguishes it from caching during actual message creation. This supports F10's counting-boundary warning. No current price or model-tokenization numerical claim is adopted in this review.
5. [IFEval evaluation_lib.py](https://raw.githubusercontent.com/google-research/google-research/master/instruction_following_eval/evaluation_lib.py) contains distinct strict/loose functions, supporting F15. [RouteLLM evaluate.py](https://raw.githubusercontent.com/lm-sys/RouteLLM/main/routellm/evals/evaluate.py) has a random-router baseline and cache-related options, supporting F16's bounded code observation. These artifacts do not validate skill-selection accuracy.

Access log: direct opens of the seven URLs above plus Agent Skills specification and Chroma's position passage; no new broad search needed. One web `find` for `loose` returned no match; a full direct open exposed both functions, so no negative factual claim relies on that failed search. Mutable source branches were inspected as dated current contents, not pinned releases.

## Handoff

Coordinator should include EVAL-1 through EVAL-5 in the architecture and implementation task acceptance checks. The research need not claim it already solved these gaps. A separate evaluator author should create the actual dataset; implementation author must not mark it independently validated. Keep broad semantic capabilities experimental or explicitly unsupported until their own measured evaluation exists.
