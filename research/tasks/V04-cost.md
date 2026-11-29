# V04: Project-derived net text-cost experiment

Owner: project_cost_benchmark. Date: 2026-11-29. State: implemented and locally checked; coordinator owns acceptance.

## Scope and implementation plan

Implement a builder-only offline experiment in `tools/benchmark_project.py`, behavioral tests in `tests/test_project_benchmark.py`, machine evidence in `benchmarks/fixtures/project-net-cost.json` and readable evidence in `benchmarks/project-net-cost.md`. Reuse the normal inventory/analyze/propose/selected-apply implementation; do not change production, existing held-out labels, or source instructions. Add no dependencies, model calls or network calls.

1. Write failing integration/accounting tests for zero, negative declared overhead, applied actual-text reduction and original preservation.
2. Snapshot actual AGENTS.md, all seven shipped phase skills, their seven invocation-policy files, two shared registries and the plugin manifest. Preserve exact UTF-8 bytes, source paths, SHA-256 and full source text in the JSON. Materialize disposable project copies with recognized `.agents/skills/` paths and working relative registry references.
3. Run three normal local workflows. Distinguish eight candidate inventory files from AGENTS.md as the sole declared loaded baseline. In the controlled mutation case, duplicate the actual final imperative AGENTS paragraph adjacent to itself, label the mutation in provenance, explicitly select the normal proposal and verify exact source-byte restoration and the original backup.
4. Charge an explicitly rendered seven-line name/description catalog, one invoked optimization body excluding frontmatter, and two explicitly declared full registry reads. Emit N=1, conditional one-time-overhead breakeven and recurring-overhead values. Record local elapsed runtime and leave provider usage, dollars and task-semantic quality null.
5. Run targeted tests, the repository suite and code checks; obtain an independent review. Regenerate evidence after source drift and report the bounded conclusion.

## Reproduction

From the repository root, one command performs the entire before/after experiment and its deterministic workflow self-checks:

```powershell
python tools/benchmark_project.py --output .verification/project-cost-final-frozen
```

The output directory must not exist. Choose a new name for subsequent runs. This prevents a benchmark run from replacing input files or existing results. The shared destination validator rejects links/reparse-point ancestors before workflow and before output creation; no portable race-free guarantee against hostile concurrent path mutation is claimed. The checked-in result/report were copied byte-for-byte from that run into the canonical benchmark paths. No live host request is observed or reconstructed.

## Measured result

All counts below use `count_text` and the named `utf8_bytes_div4_ceiling` deterministic text estimate. They are not provider token usage.

| Case | Instruction before → after | Reduction | Declared overhead | Net at N=1 |
|---|---:|---:|---:|---:|
| Actual unmodified AGENTS; CLI only | 245 → 245 | 0 | 0 | 0 |
| Actual unmodified AGENTS; declared optional skill load | 245 → 245 | 0 | 5,604 | −5,604 |
| Actual AGENTS with labeled controlled adjacent duplicate; same declared load | 353 → 245 | 108 | 5,604 | −5,496 |

Declared overhead is catalog 216 + invoked optimization body 449 + two full registry reads 4,939. The selected description is counted once in the catalog; YAML frontmatter is excluded from the invoked body. Registration policy/manifest files establish input provenance and are not asserted to be model-visible text. Full shared registry reads are a declared scenario; scoped reads could be smaller, and multiple invocations or repeat reads could cost more.

Formula: `N * observed_instruction_reduction - catalog - invoked_body - explicit_reference_reads`. With one-time overhead, the edited case reaches nonnegative net at N=52 (12 estimate units). This assumes that exact 108-unit reduction is reused in 52 subsequent requests and all charged overhead is paid only once. It does not demonstrate host reuse or caching. If the same overhead recurs per request, net stays −5,496 per request. CLI-only zero cost is already neutral at N=1; a zero-reduction case with positive overhead never breaks even under this model.

The final frozen-source run took 0.372676 local seconds total, with case workflows 0.095503 / 0.082340 / 0.107928 seconds on Windows, Python 3.14.8. Runtime includes snapshot reads, three disposable workflows, source-drift checks and implementation hashes; it excludes artifact writes. Timing varies across runs and machines.

## Provenance and drift

The machine result embeds all 18 source snapshots with exact raw-byte SHA-256, UTF-8 size, source path, temporary path and full text, plus all application Python hashes and the benchmark script hash. The original/restored AGENTS SHA-256 is `d6456720089bbb2fe35594ae1b0662908f0158efd852ae26be6d82fa85fa873c`. The script SHA-256 for the final frozen-source run is `71cc94f241a67f08eaeb95652edfa337b01136ac2e8bb955f9e48e78d2abdbc8`; semantic.py is `60fee4a01e9b37724cbae10bd23debbd6b53c2440067f3fb907e7e11a606e864` and the final contradiction-review skill is `b158a69b6b7f9b1e02fb39b28df4e0cf90aaa2f959f4e497b2e93769b213780f`.

An early integration assertion detected the documentation worker updating the contradiction-review skill after the run had completed. The test now verifies the embedded bytes/hash consistency instead of requiring unrelated concurrent source stability after process exit. The benchmark itself rejects any source change detected during the experiment. A later evidence-registry update increased the full-reference charge from 4,876 to 4,939; the canonical artifacts were rerun to capture it. Final artifact review then detected two production implementation hashes changing during parallel integration, followed by another contradiction-review skill update. Run 4 refreshes all those hashes/snapshots and includes the benchmark output-path fix. Repeated runs before those updates gave identical case results but intentionally different provenance; no stable-source reproducibility claim is made from comparing different inputs. Root should request one final rerun after documentation/registries and production changes settle, then resynchronize packaged assets. The embedded snapshots preserve what this run actually measured.

Final refresh: docs_final explicitly confirmed the public skill/registry/AGENTS source freeze after its blank-evidence quotation clarification. The final frozen-source run records that skill plus the landed semantic empty-evidence fix. The renderer now says the experiment **partially addresses P5.3**; no acceptance criterion is redefined. Canonical machine/Markdown artifacts were refreshed from that one run. A fresh comparison found all 18 source snapshots and 15 implementation hashes current and the Markdown exactly equal to the renderer output. Root owns the combined full-suite/package acceptance after this final refresh.

Independent frozen-source review by `cost_design_check` passed: all 18 embedded/current snapshots, all 15 implementation hashes, renderer agreement, 108 − 5,604 = −5,496 arithmetic, conditional N=52/+12, script/semantic hashes, 0.372676-second runtime and the partial-P5.3 limitation were checked. No blocking defect found. The reviewer made no edits and did not rerun the full suite.

## Commands and evidence

- RED: `python -m unittest discover -s tests -p test_project_benchmark.py -v` before the script existed: expected missing-command integration failure and missing-module errors. The output-preservation test was strengthened to require the actual existing-output diagnostic, so a missing script cannot falsely satisfy it.
- RED for zero/zero neutrality: the new assertion expected breakeven N=1 and observed `None`; fixed the boundary, then reran the tests.
- RED for linked output ancestors: the junction test observed exit 0 and artifact creation through a linked parent. Reused `artifacts.validate_output_path` to reject the destination before work/output, then reran successfully.
- GREEN final: `python -m unittest discover -s tests -p test_project_benchmark.py -v`: 6 passed. Tests exercise real CLI output, all three workflows, internal snapshot hashes, negative accounting, denominator/amortization, selected-description exclusion, invalid accounting inputs, refusal to overwrite an existing result directory and refusal to write below an NTFS junction.
- `python -m ruff check tools/benchmark_project.py tests/test_project_benchmark.py`: passed.
- Final frozen-source refresh: the same six targeted tests passed in 0.898 seconds, Ruff passed, and strict tool mypy passed. No new full suite was run at this stage, per coordinator instruction to reserve that for combined final verification.
- Stable-source repetition: `python tools/benchmark_project.py --output .verification/project-cost-stable-repeat`, followed by comparison with the canonical JSON excluding only the four elapsed-time fields: every remaining field identical, including all source/implementation hashes. Canonical Markdown also equals `render_markdown(JSON)` exactly, and a fresh SHA-256 check found no stale source/implementation hashes.
- `$env:MYPYPATH='src'; python -m mypy --strict tools/benchmark_project.py`: passed. A prior bare tool-only mypy attempt lacked the source import path and reported four import-not-found errors; setting the path resolved them. An inferred mixed-dictionary type was also corrected before the passing check.
- Bare `python -m unittest discover -s tests -v` without installing the package or setting PYTHONPATH: 49 discovered, 11 import errors and 2 CLI failures caused by `No module named context_xray`. This environment invocation failure is retained here rather than omitted.
- `$env:PYTHONPATH='src'; python -m unittest discover -s tests -v`: 250 tests passed, 3 expected Windows symlink privilege skips, 47.283 seconds before the final benchmark additions. Fresh final run `$env:PYTHONPATH='src'; python -m unittest discover -s tests`: 257 passed, 3 expected skips, 34.644 seconds with all six benchmark tests and current parallel changes. Coordinator still owns final integrated acceptance.
- Independent read-only reviewer `cost_design_check` inspected the code and ran the original four benchmark tests successfully. No blocking accounting/provenance defect found. Its suggested invalid-input coverage and runtime wording improvements were incorporated. Final artifact review independently verified all 18 embedded/current source snapshots, arithmetic, exact JSON-to-Markdown rendering and all five tests. The reviewer found implementation-hash drift in `capture.py`/`models.py`, prompting a refresh. After run 4, the reviewer independently reran all six tests (junction regression executed, not skipped) and verified all 18 source snapshots, all 15 current implementation hashes, rendering, script hash and recorded runtime. No blocking defect found; shared output-validator concurrency limits remain acknowledged.

## Bounded acceptance conclusion

This partially addresses P5.3 with a reproducible project-derived **net text estimate**, including zero and negative outcomes, real source provenance and an actually applied controlled edit. It does not prove provider billing savings or redefine the acceptance criterion. Provider request tokens, provider dollars, net dollars and task-semantic quality remain null. Source restoration/backup checks establish controlled transformation behavior, not semantic answer quality. Report/tool output, user messages, host wrappers, history, unobserved media/provider state and extra invocations/reads are excluded from this declared text boundary; additional overhead would lower net savings.

No production changes, model/provider calls, paid evaluation, live-host prompt assembly, or existing held-out relabeling were performed by this task.
