# V03 semantic handoff

Date: 2026-11-29. Owner: semantic_complete. State: implementation done; independent semantic_contract_review passed. Coordinator retains task verification authority.

## Contract completed

Owned files: `src/context_xray/semantic.py`, `tests/test_semantic.py`, this handoff. CLI flags and published docs were handed to their owners; no network, provider calls, installations or commits were made.

`prepare_review(report, max_usd, *, segment_ids: tuple[str, ...] | None = None, intent_baseline: str | None = None)` preserves the original positional API and finding-only report handoff. It normalizes internal tuple arrays, so an actual `build_report` result works without a JSON roundtrip. With capture data, omitted selection means all segments; explicit selection must be nonempty, unique and known. Explicit intent must be nonblank. Intent remains null when absent.

New brief fields: `selected_segment_ids`; `segments` records `{id, kind, source, start_line, text, content_sha256}`; `capture_scope` with environment, level, limitations and observation_method; `review_method` with unknown model/version; input/output constraints; declared validation limits. Segment content hashes are lowercase SHA-256 over the exact UTF-8 text, preserving newlines. Complete capture metadata is checked by the shared Capture constructor, including the new observation_method, and unknown capture fields are rejected.

Dollar estimates remain unknown: `estimated_dollars: null`, `cost_estimate: {method: 'provider_pricing_unavailable', dollars: null}`. A ceiling is not a price estimate or permission to invoke a provider. Text estimates retain the existing named local counting method.

The judgment artifact retains its original required fields: schema_version, brief_id, report_digest, method, cost_usd, input_tokens, output_tokens and judgments. Optional artifact metadata is model/version (string or null), limitations (string array). Each judgment retains id, finding_id, verdict, confidence, evidence and reasoning, plus optional method/model/version/limitations. Unknown fields fail validation.

Existing finding judgments still use known string finding_id and exact text quotes; each finding may be reviewed once. New observations use finding_id null, kind `contradiction|intent-drift|prompt-quality|routing`, and evidence `[{segment_id, content_sha256, quote}]`. Evidence must quote nonblank literal text from an exact selected segment with a matching hash; duplicate evidence is rejected. Contradictions require two distinct passages; intent drift requires the explicit baseline. Findings are not a prerequisite for observations.

Declared cost and usage may be null. Known usage is a nonnegative exact integer; known cost must be finite, nonnegative and within the brief ceiling. Booleans, invalid numbers and malformed metadata are rejected. Identity digests must be valid lowercase SHA-256 values and match the bound brief/report. Limits: 16 MiB JSON, 10,000 items per collection, 100,000 nodes, depth 40. Limit failure is an error. Imported artifacts retain `verification: externally_declared_unverified` and `experimental: true`; they contain no edit proposals or application authority.

## Verification evidence

Tests were written before implementation. Initial focused run exposed absent segment handoff/selection/observation behavior and the tuple-evidence bug. Reviewer findings then produced failing regressions for malformed capture metadata and malformed report identity before their fixes.

- `$env:PYTHONPATH = 'src'; python -m unittest discover -s tests -p test_semantic.py -v`: 19 tests passed.
- `ruff check src/context_xray/semantic.py tests/test_semantic.py`: passed.
- `mypy src/context_xray/semantic.py`: strict check passed.
- `$env:PYTHONPATH = 'src'; python -m unittest discover -s tests`: 250 tests ran in 53.868 seconds, passed with 3 skips.
- Independent read-only semantic_contract_review repeated all 19 focused tests and adversarial probes. It confirmed the capture metadata and malformed-digest fixes; selected-ID/quote/hash grounding, nullable cost/usage, known budget enforcement, legacy judgments and authority rejection passed its review.

## Limits

This validates exchange format, exact captured evidence and declared bounds. It establishes no semantic accuracy, provider billing verification, source authenticity, complete context reconstruction, dollar savings or authorization to spend. Digests detect mismatch against the supplied artifacts; they are not signatures. A syntactically valid external observation remains an experimental claim. Selection chooses captured text; source metadata never causes filesystem reads or edits. Root coordinates independent final acceptance, CLI/docs integration and packaging checks.

## Final-sweep addendum: literal empty existing evidence

The fresh final sweep found a valid report handoff failure: an empty `.agents/skills/empty/SKILL.md` produces a routing finding whose evidence text is the exact empty string, but `semantic-plan` rejected that existing finding. Whitespace-only skills had the same problem.

A real subprocess CLI regression was written and run before the fix. For both literal `''` and `' \t\r\n'`, `analyze` succeeded and the new test failed at `semantic-plan` with exit 2 and `finding evidence text required`. The fix permits literal string evidence, including empty or whitespace text, in existing findings. Existing finding judgments can quote a blank string only when it equals an entire existing literal evidence string. Blank quotes are never accepted merely as a substring of other text; empty strings cannot stand in for nonempty passages, and partial whitespace quotes are rejected. New observation evidence still requires nonblank literal quotes from selected segments with matching hashes. No evidence is fabricated or normalized.

The regression now completes `analyze` → `semantic-plan` → `semantic-import` for both skills and checks exact evidence preservation, null costs, unverified/experimental status, absence of proposals and unchanged source bytes. A separate boundary test checks exact blank equality and rejects blank/partial whitespace quotes against other passages. Published-docs owner was notified to distinguish existing literal blank evidence from the nonblank new-observation requirement.

Fresh post-fix validation:

- Focused semantic tests: 21 passed in 1.022 seconds.
- Ruff on semantic module and tests: passed.
- Strict mypy on semantic module: passed.
- Full suite: 259 tests ran in 29.018 seconds, passed with 3 skips.
- Root's `fresh_final_sweep` reviewer was notified for independent re-review. Coordinator retains final verification authority.
