# Offline evaluation and benchmark

All default checks make zero model/network calls. The 34 held-out classification cases are **original synthetic examples**, authored by the independent I07 evaluator before inspecting analyzer source or predictions on 2026-11-29. This small corpus does not establish real-world semantic accuracy, skill-selection quality, or safe-removal quality.

Run from the checkout after installing the package:

```powershell
context-xray-audit evaluate --cases benchmarks/cases.json --output evaluation.json
context-xray-audit benchmark --output benchmark.json
context-xray-audit regression benchmarks/fixtures/quality-baseline.json benchmarks/fixtures/quality-candidate.json --output regression.json
```

The last command deliberately exposes a task-reference regression even though the format metric passes. Alternatively call `evaluation.evaluate(Path(...))`, `evaluation.benchmark(Path(...))`, and `evaluation.compare_quality(baseline, candidate, tolerance=0.0)` directly. Benchmark fixture assets are consumed from this tree, or from packaged `context_xray/resources/benchmarks/fixtures/` in an installed wheel. No fixture files are edited.

## Exact-label corpus and scope

Each case fixes the input segment kind, text, source identity, start line, temporary project files, analyzer configuration, expected analyzer, and exact evidence locations. Line spans are inclusive, one-based, offset by the segment's `start_line`; CRLF is one line break, and literal passages are preserved. An unordered pair must match both source identities and both ranges. A wrong pair earns FP=1/FN=1; an extra copy of a correct prediction earns FP=1. Three repeated paragraphs are labeled as all three unordered pairs. This differs from the implementation's first-to-each convention and is retained as a visible missing pair. Duplicate-text observations across roles do not imply removal eligibility.

Only `assessed_analyzers` are scored for a case; unrelated analyzer findings are validated but outside that case's labels. The corpus covers six analyzers with positive and negative cases: exact paragraph identity and its 39/40/41-character threshold; explicit opposed constraints, quoted/conditional/different-actor negatives, and broader quantified/workflow contradiction positives; percent-decoded/local/external/example references; strict byte-estimate tool-output boundaries; empty/colliding/multiline skill metadata; and active versus literal prompt placeholders. All expected positives stay in recall. `semantic-challenge` rows separately expose contradiction capabilities beyond the narrow local grammar. The corpus's `supported` label describes the intended observable category; it does not expand the implementation's narrower grammar.

The implementation supports unconditional `Always`/`Never` and `You must`/`You must not` with identical normalized predicates within one segment and heading scope; conditions, actors and examples can require abstention. Its prompt advisory currently handles declared field lines such as `Task: TODO`, and does not cover arbitrary active TODO instructions or inline placeholders. See analyzer module documentation for the YAML/reference subsets. These limits must not erase missed expected positives.

`by_split` keeps `development` and `heldout` metrics separate when those split names occur. This published corpus contains only held-out cases; the analyzer author's development examples live in `tests/test_analyzers.py` and are not presented as independent evaluation. Every analyzer reports TP, FP, FN, support, case counts, precision, recall, explicit abstention cases, no-finding positive cases, and execution/decision coverage, plus separate supported/challenge tables. Undefined denominators are `null`. A returned `metadata_unsupported` limitation is an explicit abstention; other empty outputs do not identify whether the analyzer abstained or decided negative, so `no_finding_positive_cases` is reported separately. Malformed corpus, parser errors and analyzer failures raise visible errors and cannot be scored as clean negatives. No aggregate accuracy is reported.

Case SHA-256 values cover canonical UTF-8 JSON with sorted keys and compact separators, excluding only each case's `sha256` field. The output includes the complete dataset byte hash, count method, analyzer version, and configuration hashes. A changed threshold, label or text invalidates its original hash. Imported data rejects duplicate keys/IDs, unknown analyzers, booleans as integers, NaN/infinity, unsafe fixture paths, duplicate source identities, out-of-bounds/reversed spans, wrong evidence arity and stale case fingerprints. The corpus is capped at 8 MiB and JSON depth 64.

The original frozen file hash is `b8bd67f740f57ba0ce139441644b1edb6aaeb481bd71bb3db398d9562708875f`; its complete bytes are retained in `fixtures/frozen-original-cases.json`. One label correction is documented in `fixtures/adjudications.json` and the dataset freeze record: H-O04 was literally `???` after Windows pipeline encoding, so three bytes equal the configured one-unit threshold and the correct label is negative. The originally intended non-ASCII input was never present in the frozen case. The input and threshold were preserved; only the erroneous label/rationale changed. The corrected dataset hash is `1bfc82f5e8b66f2393db3ae76fa178ee5860561ef9585f6213df8178f2401f94`. No other post-prediction labels were changed or tuned.

## Measured synthetic results

The recorded result is `fixtures/evaluation-result.json`, rerun 2026-11-29 with analyzer version 1 and default 40-character duplicate minimum except explicit per-case tool limits. Fractions below are corpus measurements, not calibrated confidence or production accuracy.

| Analyzer | Cases | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| duplicate | 8 | 6 | 0 | 1 | 1 | 6/7 |
| contradiction | 8 | 2 | 0 | 2 | 1 | 2/4 |
| stale-reference | 5 | 1 | 0 | 0 | 1 | 1/1 |
| oversized-output | 4 | 1 | 0 | 0 | 1 | 1/1 |
| routing | 5 | 2 | 0 | 0 | 1 | 2/2 |
| prompt-quality | 4 | 0 | 0 | 2 | null | 0/2 |

All 34 cases executed. Both semantic contradiction positives were missed (challenge recall 0/2); supported modal opposition recall was 2/2. Two prompt-quality positives were missed. No explicit metadata parsing abstentions occurred in this corpus. The small number of labels per category is a material limitation. No real-session classification accuracy was measured.

## Before/after benchmark and provenance

`fixtures/synthetic-projects.json` defines two original synthetic project copies. The first includes adjacent duplicate instructions, opposed rules, a missing local reference, and a skill with a vague description. The benchmark inventories the temporary root, analyzes it, proposes edits, explicitly selects the available safe duplicate proposals, applies through the normal stale-file/preflight path, then inventories and analyzes again. Contradiction/missing-reference advisories remain for human review. Vague skill wording is fixture input; detection or routing quality is not claimed. The second project contains no duplicate and applies no edit.

`fixtures/benchmark-result.json` records the local run: the selected duplicate removal reduced eligible file bytes by **71** and counted-text estimate by **17**; the unchanged case reduced both by **0**. Potential estimated reduction and observed applied-text reduction are separate fields. Counts use `utf8_bytes_div4_ceiling`, summing each segment's estimate. These are text estimates and local file differences, not provider tokens, inference savings, billed dollars, net savings or quality improvements. The command measures local wall time and declares zero model calls and zero default skill catalog injection. Unknown provider request savings, provider-dollar savings, net cost and downstream quality remain `null`/`not_measured`.

The separate Codex fixture comes from the recorded R01 2026-11-29 local scripted-provider experiment using codex-cli 0.172.0. It is **recorded client-request structure with redacted contents**, not a real model response or synthetic classification case. The derived benchmark copy disambiguates identical redacted message IDs by input index so the strict importer can preserve record identity; original/derived hashes and this transformation are in `fixtures/provenance.json`. Counts describe only redacted imported text. The original request's usage and provider-final context are unknown. This fixture is imported and counted separately and is never edited or included in classification metrics. Missing recorded assets are reported as `recorded_request: null`.

## Paired quality artifact schema

The version-1 schema is strict; no extra fields are accepted:

```json
{
  "schema_version": 1,
  "evaluator": {"id": "reference-check", "version": "1"},
  "generation": {"model": "declared-model", "settings": {}},
  "metrics": {
    "format": {"method": "json-parse", "version": "1", "scope": "format", "higher_is_better": true}
  },
  "results": [{"prompt_id": "p1", "prompt": "Answer as JSON.", "output": "{}", "metrics": {"format": 1}}]
}
```

Metric scopes are `format`, `task-reference`, or `external-judgment`. Every row has every defined metric, with finite numeric scores excluding booleans. IDs are nonempty/unique; prompt text, prompt ID sets, evaluator metadata, metric definitions and model/settings must match across paired artifacts. Row order may differ. Nested settings must contain only finite JSON values with string object keys. Scores are declared measurements, and imported external judgments are not independently verified by this comparison. Preserve the actual evaluator inputs (`prompt` and `output`) and evaluator versions in each artifact.

Every prompt/metric is compared independently as higher-is-better. A regression fails unless within the explicit nonnegative finite tolerance; improvements elsewhere cannot offset it. Missing baseline/candidate returns `unverified` with `passed: null`; malformed or incomparable artifacts raise errors. Outputs include baseline/candidate values, exact integer-safe deltas, tolerance and scopes. Passing format checks, references, or externally declared scores never changes `overall_quality: not_measured` into a global semantic-quality claim. The supplied quality example preserves a required release date in baseline and drops it in candidate: format scores remain 1, while the separately declared task-reference score falls from 1 to 0. No live model quality was measured.
