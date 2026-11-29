# V03 performance repair

Date: 2026-11-29. Author: `fix_analyzer_perf`. Owned outputs: `src/context_xray/analyzers.py`, `tests/test_analyzers.py`, this record. No commits, dependency changes, threshold changes, or heldout-driven tuning. Local synthetic inputs only; no network/model calls.

## Reproduction and cause

Before editing production code, ran the complete public `analyze()` path on a single instruction segment containing `"Task:\n" * fields`, with default configuration and source `AGENTS.md`. This is valid input: 20,000 fields occupy only 120,000 UTF-8 bytes. `_prompt_quality()` called `segment.text.splitlines()[index + 1:]` for every empty field, repeatedly allocating the complete line list and copying the remaining suffix. Cost therefore grew quadratically even though the next line was adjacent. A separate cProfile run at 1,000 fields recorded 1,004 `splitlines()` calls in full analysis.

Read every `_active_lines()` and `_prompt_quality()` caller before editing. Existing filtering is intentionally conservative. Empty-field lookahead must inspect the first nonempty **raw** following line, including inactive fences, quotes, comments and indented text; using only active lines would change findings.

## Test first, then repair

Added `test_repeated_prompt_fields_do_not_resplit_the_prompt`, which profiles real full analysis at 32 and 256 repeated fields, checks all expected findings and first/last evidence offsets, and requires split calls to remain bounded as field count grows. It has no elapsed-time assertion. Before the fix, the regression failed as intended: 260 split calls at 256 fields exceeded the 37-call budget derived from the 32-field run (36 calls plus one).

Added a literal expected-evidence matrix for blank gaps, adjacent fields, CRLF and Unicode line separators, headings, EOF, indented inactive fields, fences, quotes, comments, explicit placeholders with body text, preserved whitespace, and a segment starting at line 17. This matrix already passed the original implementation and protects its semantics.

`_prompt_quality()` now splits once and passes the same raw lines to `_active_lines()`. A forward-only cursor finds the first raw nonempty following line without suffix copies. Active indices increase, so the cursor never returns to earlier gaps. Other `_active_lines()` callers retain their original default behavior. Lookahead requires linear scanning and one line list; each emitted finding still carries the original source, text, offsets and identity.

## Deterministic benchmark

Windows, CPython 3.14.8. One local elapsed measurement per size before and after; times are observations on this host, not universal latency guarantees. Only `analyze()` is timed; fixture construction and output hashing occur outside the timer. Output order, counts and complete serialized finding hashes match before and after.

| Fields | UTF-8 bytes | Findings before / after | Before seconds | After seconds |
|---|---:|---:|---:|---:|
| 5,000 | 30,000 | 5,000 / 5,000 | 1.238239 | 0.428740 |
| 10,000 | 60,000 | 10,000 / 10,000 | 4.557359 | 0.934158 |
| 20,000 | 120,000 | 20,000 / 20,000 | 17.488058 | 1.930442 |

Full-finding SHA-256 values (same before/after):

| Fields | SHA-256 of sorted-key JSON containing every complete finding |
|---|---|
| 5,000 | `4322d937299ed558e340b686790328a3c16e34bcd016451249c8c4884137f34a` |
| 10,000 | `c9268cb704c9576c88792bc63d98718d8ebccea1141ad061e9da11a92e4cbab8` |
| 20,000 | `d82dc125ca4345bc91309d0bdfd814e7bd37d740b5455023eb1055c18f921ef8` |

At 1,000 fields, full-analysis profiled `splitlines()` calls fell from 1,004 to four. Remaining calls are the bounded passes used by other analyzers. The 20,000-field observed elapsed time improved about ninefold while retaining all 20,000 findings; output construction remains proportional to finding count.

Reproduce from checkout root with `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH = (Join-Path (Get-Location) 'src')`), then run this Python body:

```python
import cProfile
import hashlib
import json
import platform
import pstats
from dataclasses import asdict
from time import perf_counter

from context_xray.analyzers import analyze
from context_xray.models import Capture, Segment

print(json.dumps({'python': platform.python_version()}))
for fields in (5000, 10000, 20000):
    text = 'Task:\n' * fields
    capture = Capture(
        'generic', 'inventory',
        (Segment('one', 'instruction', text, 'AGENTS.md'),), (),
    )
    started = perf_counter()
    findings = analyze(capture)
    elapsed = perf_counter() - started
    digest = hashlib.sha256(
        json.dumps([asdict(f) for f in findings], sort_keys=True).encode()
    ).hexdigest()
    print(json.dumps({
        'fields': fields, 'utf8_bytes': len(text.encode()),
        'findings': len(findings), 'seconds': round(elapsed, 6),
        'findings_sha256': digest,
    }), flush=True)
profile = cProfile.Profile()
capture = Capture(
    'generic', 'inventory',
    (Segment('one', 'instruction', 'Task:\n' * 1000, 'AGENTS.md'),), (),
)
profile.runcall(analyze, capture)
print(json.dumps({
    'profile_fields': 1000,
    'splitlines_calls': sum(
        row[0] for key, row in pstats.Stats(profile).stats.items()
        if 'splitlines' in key[2]
    ),
}))
```

## Verification and independent review

- `python -m unittest discover -s tests -p test_analyzers.py -v`: 36 passed after the fix (0.089 seconds); regression was observed failing before it.
- `python -m ruff check src/context_xray/analyzers.py tests/test_analyzers.py`: passed.
- `python -m mypy --strict src/context_xray/analyzers.py`: passed.
- `review_prompt_semantics`, a different read-only agent, found no issues, reran all 36 analyzer tests successfully, and compared the original and new `_prompt_quality()` implementations on 5,000 deterministic synthetic cases (seed 20261129, varied separators, inactive/raw contexts, placeholders, segment kinds and offsets): complete findings were equal in every case. Coordinator acceptance remains separate.
- `python -m unittest discover -s tests -v`: full shared-tree run completed 244 tests in 28.439 seconds, with seven failures, six errors and three optional symlink skips. All analyzer tests passed. Other agents were adding test-first changes concurrently; the following failures/errors were reported to the coordinator and were not edited in this repair:

| Test | Result at this shared-tree snapshot |
|---|---|
| `test_capture.RequestTests.test_anthropic_tool_result_can_omit_content_without_losing_metadata` | Error: omitted result content rejected as a non-array |
| `test_capture.RequestTests.test_legacy_function_call_can_omit_content_and_preserves_call_metadata` | Error: omitted assistant content rejected |
| `test_capture.RequestTests.test_legacy_function_call_rejects_malformed_supplied_call` | Four subtest failures: malformed calls not rejected |
| `test_capture.RequestTests.test_serialized_import_overrides_claimed_local_observation_method` | Error: unknown serialized field |
| `test_project_benchmark.ProjectBenchmarkTests.test_accounting_charges_overhead_once_and_exposes_amortization_assumption` | Error: new benchmark module not yet present |
| `test_project_benchmark.ProjectBenchmarkTests.test_selected_description_is_only_in_catalog_not_invoked_body` | Error: new benchmark module not yet present |
| `test_project_benchmark.ProjectBenchmarkTests.test_real_project_workflow_reports_zero_negative_and_observed_reduction` | Failure: new benchmark script not yet present |
| `test_report.ReportTests.test_capture_provenance_distinguishes_local_inventory_and_imported_request` | Failure: timestamp scope |
| `test_report.ReportTests.test_imported_inventory_does_not_claim_local_file_access_or_decode` | Error: imported roundtrip rejected |
| `test_report.ReportTests.test_undeclared_observation_does_not_infer_file_reads_from_inventory_level` | Failure: observation method |

This record establishes the local repair and its scoped checks. It does not claim that the concurrent full tree passed or that unrelated analyzer paths are globally performance-bounded.
