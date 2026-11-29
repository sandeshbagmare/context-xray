# V03 CLI source preservation and benchmark output corrections

Implemented 2026-11-29 by `fix_cli_outputs`; coordinator verification remains separate. Read contributor instructions, status/task queue, architecture, the existing writers and callers, and the independent findings in [V02-code](../reviews/V02-code.md). All reproduction inputs were synthetic and disposable. No commits, installations, network requests or model calls were made.

## Corrections

- `src/context_xray/artifacts.py` extracts the existing checked JSON writer and destination policy into a shared module. Serialization completes before filesystem creation; destination validation runs before creation and again before replacement. The shared source guard compares resolved paths and existing file identity, covering Windows case aliases, junction input aliases, hardlinks and NTFS alternate data streams.
- `src/context_xray/cli.py` preflights every planned analysis artifact before running analysis or writing status. Imported inputs cannot coincide with status/results/workbook or reside within the active cache. `--no-cache` leaves that unused directory outside the collision check. Failed preflight does not trigger a failed-status write.
- Capture, semantic plan/import, explicit/implicit evaluation cases, and both regression inputs cannot be replaced through `--output`, including malformed-input failures. Each output command preflights its JSON destination before computation.
- `evaluation.benchmark(output: Path)` retains its public signature, validates the destination before computation, protects consumed repository/package fixture paths, and uses the shared JSON writer. The CLI no longer writes the benchmark result a second time. The old unchecked `_write_result` was removed; `evaluate` itself has no output writer.
- `semantic-plan` accepts repeatable `--segment-id` plus explicit-text `--intent-baseline`; those options pass to the semantic API without making a model call. Existing commands without the new options continue to pass.

## Regression evidence

Before implementation, new tests reproduced source replacement for `status.json`, `results.json` and `workbook.html`, failed-status side effects on rejected/malformed inputs, case aliases, removal of an input NTFS alternate stream, and both CLI/public-library benchmark replacement through real junctions or an `AGENTS.md` destination. A separate regression reproduced benchmark replacement of its consumed fixture in a disposable project tree. Broad output/source collisions were also observed for capture, semantic-plan/import, evaluate and regression. Each regression was run red before its corresponding change and green afterward.

The tests assert unchanged input bytes and absence of extra artifacts on rejection, rather than only checking exit codes. Windows junction and alternate-stream tests actually ran on this host. The cache-subtree check is deliberately conservative while the cache is enabled; source files inside an unused cache directory remain supported with `--no-cache`.

Latest checks on the combined working tree:

```text
PYTHONPATH=src python -m unittest discover -s tests
Ran 254 tests in 39.486s; OK (skipped=3)

python -m ruff check src tests tools
All checks passed!

python -m mypy --strict src/context_xray
Success: no issues found in 14 source files
```

The three full-suite skips require unavailable file-symlink privileges; actual junction tests passed. An earlier combined run caught a semantic worker's in-flight red test and an unrelated documentation import-order lint issue; both were corrected before the successful final checks above. Focused evaluation suite: 20 passing tests; CLI adversarial suite: 33 passing tests in the combined run.

Independent reviewer `final_code_review` separately reread the original CLI/benchmark correction and reran original source-collision, wrong-suffix and real-junction probes successfully; the final fixture-source extension was sent for inclusion in their correction addendum. The design subreview identified the NTFS stream alias and the implementation covers it with real filesystem identity checks.

## Limits

These checks assume a stable workspace and do not claim protection against hostile concurrent filesystem replacement. No rebuilt wheel, other operating system, browser workflow or provider behavior was verified by this task. Only the coordinator marks overall work verified.
