# V02 independent acceptance and measurement review

Date: 2026-11-29. Reviewer: `acceptance_review`, with independent read-only cost review by `cost_evidence`. Neither reviewer authored the evaluated implementation or corpus. Only this report was edited. Commands used the source checkout with `PYTHONPATH=src`, Python bytecode disabled, disposable output/project directories, and no provider/network calls. This is an assessment of observed artifacts, not permission to waive requirements.

What this change does: the package imports bounded context observations, runs local candidate detectors, exports a selection workbook, and applies selected eligible duplicate removals. Its published measurements distinguish text estimates from provider usage, and its quality comparator does not promote format checks into global answer-quality claims.

**Initial verdict: the bounded beta has useful, reproducible evidence, but full acceptance of the original request is not established.** Several limitations are disclosed honestly; disclosure alone does not turn an unimplemented product requirement or an unperformed measurement into a pass. The coordinator was notified of the concrete issues below while implementation continued. A later addendum must identify which ones were independently rechecked after corrections.

## Verified measurement evidence

`evaluation.evaluate(Path('benchmarks/cases.json'))` exactly equaled the complete published `benchmarks/fixtures/evaluation-result.json`, including hashes, predictions and split metrics. The corpus contains 34 original synthetic held-out cases and no claimed real-session classification data.

| Analyzer | Assessed cases | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| duplicate | 8 | 6 | 0 | 1 | 1 | 6/7 |
| contradiction | 8 | 2 | 0 | 2 | 1 | 2/4 |
| stale-reference | 5 | 1 | 0 | 0 | 1 | 1/1 |
| oversized-output | 4 | 1 | 0 | 0 | 1 | 1/1 |
| routing | 5 | 2 | 0 | 0 | 1 | 2/2 |
| prompt-quality | 4 | 0 | 0 | 2 | null | 0/2 |

These are exact-label observations on a small corpus, not production accuracy or probabilities of correctness. Both broader semantic contradiction positives remain false negatives. The prompt-quality detector misses both corpus positives. Neither result is hidden by limiting the denominator to the implementation grammar. One repeated-paragraph pair remains a miss under all-pairs labels. This is appropriate evaluation honesty, not a reason to relabel or tune the held-out set.

Scoring in `src/context_xray/evaluation.py:274-294` validates evidence locations/text and consumes expected/predicted labels one-to-one. Wrong pairs earn FP and FN; repeated predictions cannot reuse one expected label. Undefined ratios stay null. Explicit metadata abstentions are distinct from unexplained silence (`:303-324`, `:383-399`). Parser/execution failures are visible errors rather than clean negatives.

The original frozen corpus SHA-256 is `b8bd67f740f57ba0ce139441644b1edb6aaeb481bd71bb3db398d9562708875f`; current SHA-256 is `1bfc82f5e8b66f2393db3ae76fa178ee5860561ef9585f6213df8178f2401f94`. An independent byte/field comparison found exactly one changed case, H-O04, with only `rationale`, `expected`, and `sha256` changed. The literal input and threshold are unchanged. The visible adjudication therefore accounts for the observed label correction; no other post-prediction case change was found.

The fresh benchmark reproduced 71 file bytes / 17 `utf8_bytes_div4_ceiling` text units removed, and 0 / 0 for the unchanged case. Provider request savings, dollars, net cost and downstream quality stayed null/not measured. No positive provider or net savings claim was found in the reviewed code/docs. `report.py` keeps potential file reductions and unobserved provider usage separate. `C-SAVINGS` correctly remains unverified.

The paired quality example correctly produced `status: regressed`, `passed: false`: JSON format stayed 1, while the required-release-date score fell from 1 to 0. Overall quality stayed `not_measured`. This establishes that the comparison gate exposes that declared regression; it is not a live model before/after experiment.

## Findings requiring closure before a full-completion claim

1. **The direct library report-to-semantic flow rejects valid reports.** (`src/context_xray/semantic.py:36-48`; `src/context_xray/report.py:151`.)
   - **What this is:** `prepare_review` is the public library handoff for reports produced by `build_report`.
   - **Problem:** `build_report` retains dataclass evidence tuples, but `_evidence` requires a list. A capture containing skill text `---\nname: a\n---\nTask: TODO\n` produces valid findings, yet `prepare_review(build_report(capture, analyze(capture), ()), 1)` raises `ValueError: finding evidence required`. A JSON round-trip hides the failure, which is why CLI tests pass.
   - **Fix:** Accept the valid internal sequence representation or normalize the report once at this boundary. Add a direct integration regression using actual analyzer/report output.
   - **If skipped:** Library users cannot use the documented module composition when a report contains findings. Sent to the coordinator for the semantic worker.

2. **The initial semantic brief cannot investigate missed context or supplied intent.** (`src/context_xray/semantic.py:62-110`; `src/context_xray/analyzers.py:229`, `:517-519`; `research/reviews/I04.md:39`.)
   - **What this is:** The user's request includes contradictions across files/skills/stages and drift from an explicit intended behavior.
   - **Problem:** The initial brief contains only existing findings, says “Review only the supplied findings,” and fixes `intent_baseline` to null. Two instruction segments at `AGENTS.md` and `CLAUDE.md` containing `Always retain audit logs.` and `Never retain audit logs.` produce no local findings and an empty semantic brief, with neither captured segment supplied. The external reviewer cannot recover this miss. No supplied-intent argument exists.
   - **Fix:** Carry explicitly selected capture segments with IDs/hashes/coordinates, an optional explicit intent baseline and input/output constraints, and a strict result path for newly discovered experimental findings. Preserve the null baseline and abstention when intent is absent. Verify a cross-file discovery handoff and supplied-intent round trip independently; do not claim validated semantic accuracy from schema tests.
   - **If skipped:** The feature adjudicates only local candidates and cannot perform the broader advertised assessment. The capability registry currently discloses this gap; the root coordinator reported that a worker is extending the protocol.

3. **The original cost benchmark does not establish realistic-project net cost.** (`src/context_xray/evaluation.py:462-525`; `benchmarks/fixtures/synthetic-projects.json`; `docs/capabilities.json:108-116`.)
   - **What this is:** P5.3 requires realistic-project net-effect measurement, including cases saving nothing; P1 section 3.4 requires the plugin's own cost to be subtracted.
   - **Problem:** The original benchmark uses two tiny synthetic inputs, with 335 and 56 counted bytes, and charges neither installed skill metadata nor invocation/reference text. It honestly leaves net cost unknown, so it does not prove the requested net effect. P5.4 permits stating this unknown; it does not itself establish P5.3.
   - **Fix:** Add frozen realistic project-derived text scenarios with explicit load boundaries and actual shipped overhead, described below. Keep provider usage/dollars unknown unless compatible usage evidence exists. Run a paired task-quality experiment before claiming removals preserve behavior.
   - **If skipped:** The final report can claim a selected local reduction and zero local model calls, but cannot claim measured real-provider or net savings.

4. **The docs check cannot reject a newly added unsourced claim.** (`tools/check_docs.py:119-229`; `docs/capabilities.json:131-138`.)
   - **What this is:** P4.3 asks for an automated failure when skills/docs diverge or a claim lacks a source.
   - **Problem:** In a disposable copy of the actual `docs/` and `plugin/` trees, `check(temp_root)` returned `[]`. Appending `This plugin provably eliminates every semantic error in every model.` to the analysis skill still returned `[]`. Existing capability/evidence IDs remain valid, so arbitrary new prose is unbound. The checker correctly describes itself as structural, which avoids a false implementation claim but leaves the requested coverage gate incomplete.
   - **Fix:** Make source-backed product claims explicit units and bind each authored claim/block to a reviewed evidence mapping, or generate shared claim text from the registry; reject changed/unmapped claim content. Add a mutation test with the unsourced added sentence. Continue to describe source truth as an independent human/source-review responsibility; automatic semantic fact checking is not established by IDs or hashes.
   - **If skipped:** Source/skill reference consistency passes while unsupported behavioral assertions can ship unchanged.

5. **The integrated acceptance account was absent/stale in the initial snapshot.** (`FINAL_REPORT.md` absent; `STATUS.md`; `TASKS.md`.)
   - **What this is:** P5.4 requires quantified verified/unverified results and open questions; builder continuity requires current durable status.
   - **Problem:** The initial overview still says architecture is moving to implementation and central tasks remain queued/running despite implementation/review outputs. There is no final acceptance report to reconcile measurements, runtime limits, unresolved original requirements or the latest artifact snapshot.
   - **Fix:** After integration, write the final report and criterion-to-evidence matrix; update status/tasks without marking authors' work self-verified. Record current final artifact hashes and repeat installed checks if those artifacts predate fixes.
   - **If skipped:** A later agent/user cannot reliably distinguish the tested beta from work still required. The coordinator is already preparing this closure work.

## Acceptance boundaries: allowed limitations versus unmet work

| Criterion | Evidence in the reviewed initial snapshot | Acceptance interpretation |
|---|---|---|
| P5.1 capture correctness or exact explanation | One recorded Codex 0.172.0 loopback/scripted-provider session; per-host source-linked observation limits | The documented inability to infer provider-final context, original files from JSON pointers, or hidden state is an allowed honest boundary. It does not require fabricating full capture. Other hosts' native paths remain documentation-only/unexercised; “untested” alone is not experimental proof that a surface cannot be used. Do not claim all-host runtime verification. |
| P5.2 measured accuracy per analyzer | Six categories, frozen independent synthetic corpus, exact scoring and reported misses | Met for these six narrowly scoped local categories. Semantic intent drift, broad contradiction detection, and actual routing-selection quality remain experimental/unmeasured; their absence is not hidden by the local scores. No minimum accuracy was specified, so zero measured prompt-quality recall is a reported result, not by itself a failed measurement criterion. |
| P5.3 realistic-project net cost | Two tiny synthetic local reductions, no provider usage or skill-load measurement | Not established in the initial snapshot. Realistic declared-load text accounting can establish a useful proxy; retain its assumptions and distinguish it from measured host/provider effect. |
| P5.4 quantified final report | Scattered measured results and honest nulls; no final report | Pending integration. A final report can satisfy truthful reporting while retaining explicitly unmet product requirements. |
| P4.3 skills/docs/source synchronization | Shared registry copies, status/evidence ID/link checks | Structural consistency exists. Arbitrary prose claim coverage is not enforced, as the mutation above demonstrates. |
| P4.1 public Pages site | Local static site and prepared publication process | Public deployment remains unverified until a real remote, successful deployment and public URL are observed. Local HTML is a completed artifact, not public Pages evidence. |

Additional original product requirements remain distinguishable from accuracy/capture limits: general prompt-amendment selection/application beyond safe duplicate removal; project-specific search/recommendation of current skills/agents/routing setups; live host-native adapters where feasible; and a fully exhaustive public-domain catalogue. The current bounded catalogue/manual guidance can be useful, but neither a P5.1 capture caveat nor a P5.4 disclosure retroactively implements these requirements. Where the final release intentionally remains bounded, list them explicitly as open instead of saying every original acceptance criterion is met. The architecture and earlier D01/I04 reviews already preserve this distinction.

## Smallest realistic cost experiment that remains honest

Use a separate benchmark fixture, never the held-out labels. Freeze actual project `AGENTS.md` and current shipped skills/registry bytes with hashes and provenance into disposable project copies. Treat copied paths/load choices as modeled context; these are actual-project-derived text, not recorded host usage.

Use three scenarios: unmodified project with CLI-only execution and no added context (zero); the same unchanged project with explicitly loaded catalog plus one analysis invocation (negative); and a labeled injected adjacent duplicate of an actual instruction paragraph, removed through normal selected apply, with catalog/invocation/reference overhead charged (possibly still negative). Include realistic existing project instructions as the loaded baseline, and keep the much larger inventory of candidate files separate.

For a stated number `N` of later loads, compute `net_estimated_text_units = N * observed_eligible_loaded_instruction_reduction - catalog_units - invoked_body_units - explicitly_read_reference_units - external_review_text_units`. State exactly whether each overhead is once or repeated. Do not count every installed skill body as loaded baseline context, charge its invocation again, or assume overhead is amortized. Use the same named counting method and preserve negative results. No conversion into dollars follows from byte estimates.

Independent current-source sizing gives one useful control: seven modeled `name + newline + description` records total 212 estimated units; the analysis skill body excluding frontmatter totals 397. With no edit the modeled net is -609 before reference reads. Explicitly reading the complete capability/evidence registries once adds 4,876 units, making -5,485. These numbers depend on current bytes and the declared rendering, so rerun/freeze them in the implemented benchmark. A positive savings case is not necessary to demonstrate honest accounting.

## Fresh checks and limits

| Command / experiment | Observed result |
|---|---|
| `python -B -m unittest discover -s tests -p test_evaluation.py -v` | 17 passed |
| `python -B -m unittest discover -s tests -p test_semantic.py -v` | 4 passed; does not cover direct `build_report` tuple handoff |
| `python -B -m unittest discover -s tests -p test_cli_adversarial.py -v` | 24 passed |
| Independent cost review: `test_report.py` | 16 passed, 1 file-symlink privilege skip |
| Source CLI `evaluate --cases benchmarks/cases.json --output <temp>` | Exit 0, valid schema-1 artifact, empty stderr |
| Source CLI `benchmark --output <temp>` | Exit 0, valid schema-1 artifact, empty stderr |
| Source CLI paired example `regression ... --output <temp>` | Exit 1 as expected, `regressed` artifact, empty stderr |
| `python -B tools/check_docs.py` | Exit 0; explicitly structural, no source truth/freshness claim |
| Fresh full evaluation versus published result | Complete equality |
| Frozen-original versus current corpus | Only H-O04 rationale/label/hash differ; source input/config unchanged |
| Direct report-to-semantic API probe | Reproduced tuple-evidence rejection |
| Cross-file opposite-rule brief probe | Zero candidates; no segments or intent supplied to initial external brief |
| Temporary unsourced-skill-sentence mutation | Incorrectly still passes structural gate |

Not checked: actual live model quality, real billing, all-host sessions, final rebuilt artifacts, public publication, every external source's current truth, or every original domain item. Existing independent source/capture/security/package reviews were read as dated evidence, not silently treated as fresh reruns by this reviewer. Only the coordinator may mark work verified.

## Correction-closure addendum — 2026-11-29

The coordinator requested a fresh review after the semantic handoff, project-derived cost experiment, reviewed-content gate and delivery report were integrated. This addendum supersedes the initial absence/scope observations only where stated below. The initial reproductions remain part of the audit trail. Source/public documentation was stable during the checks; builder reports and a separately discovered empty-evidence fix were still being integrated. No production files, labels or public documentation were edited by this reviewer.

### Disposition of the five initial items

1. **Original tuple-evidence API defect: corrected and independently reproduced as fixed.** The exact initial direct `prepare_review(build_report(capture, analyze(capture), ()), 1)` flow on a skill with `Task: TODO` now returns `awaiting_external_review` with both findings. `semantic._object` normalizes internal tuple arrays before validation. All 19 semantic tests passed in a fresh run, including `test_internal_report_tuple_evidence_is_supported`. This does not close a new, separately reported fresh-sweep issue: a legitimate empty skill can have empty existing-finding evidence, which the review handoff still rejects at this checkpoint. The coordinator assigned that focused correction and independent re-review; final semantic completion remains contingent on it.

2. **Missing captured-segment/intent handoff: corrected for the exchange contract.** The two opposite rules in separate instruction files still yield zero local candidates, preserving the local detector's limited scope, but `prepare_review` now supplies both exact segments, source coordinates and verified SHA-256 content hashes to the external reviewer. A newly supplied contradiction observation with exact segment quotes imports successfully as `externally_declared_unverified`, `experimental: true`, with null cost/usage. Explicit intent survives the brief and permits an intent-drift observation; omitting intent rejects that observation. Selected-ID/hash/quote checks and null/invalid-known-cost tests pass. A fresh actual-module CLI `semantic-plan` with repeated `--segment-id` and `--intent-baseline`, followed by `semantic-import`, exited 0/0 with empty stderr. No real semantic reviewer/model ran. The correction enables grounded review beyond local findings; it does not establish semantic accuracy, billing or accepted edits.

3. **Uncharged realistic text overhead: corrected for a reproducible offline proxy; original provider-cost acceptance remains open.** `tools/benchmark_project.py` now freezes 18 real project-derived source snapshots and uses disposable copies through normal inventory/analyze/propose/selected-apply. Eight recognized instruction/skill files form the candidate inventory, while only AGENTS.md is declared loaded baseline text. The cost subreviewer independently reran the CLI and compared the complete machine result recursively after excluding only `elapsed_local_seconds`: equality. Every embedded source text/byte length/SHA-256 and every recorded implementation hash matched current files at this checkpoint. Independent UTF-8 byte arithmetic, without importing the product counter, reproduced the following values:

   | Declared-load case | Applied instruction reduction | Charged overhead | Net estimated text units at N=1 |
   |---|---:|---:|---:|
   | Unmodified CLI-only | 0 | 0 | 0 |
   | Unmodified with optional skill/reference load | 0 | 5,604 | -5,604 |
   | Controlled duplicate removed with that optional load | 108 | 5,604 | -5,496 |

   Overhead is 216 catalog + 449 invoked optimization body + 4,939 full reference-read units. Frontmatter is not charged twice. Conditional one-time breakeven is 52 later loads; recurring overhead stays negative. Excluded host/report/history/media text and the unobserved host-load/amortization assumptions are disclosed, so the table is a bounded estimate rather than a full request-cost account. All provider request usage, dollars, net dollars and task-semantic quality remain null. Six project-benchmark tests passed, including the Windows junction boundary. The benchmark partially addresses P5.3; it cannot redefine P5.3 as an offline proxy or prove actual provider savings. Regenerate implementation provenance after the pending semantic code change even if these text values stay identical.

4. **Unreviewed prose passing the gate: corrected by a procedural content-review boundary.** `docs/reviewed-content.json` covers 39 public files with exact hashes/evidence families, and a separately authored `V03-docs-content.json` binds the manifest digest after factual/source review. Fresh recomputation found zero file-hash mismatches; the independent review matches the current manifest and names a different author/reviewer. In a complete disposable copy, the baseline `check(root)` returns `[]`; appending the original unsupported sentence now returns `unreviewed content drift: plugin/skills/context-xray-analysis/SKILL.md`. All 16 docs tests and the real checker passed. Changed manifests cannot reuse the old approval; newly public files also fail. This closes the demonstrated coverage bypass. The gate enforces exact reviewed bytes, not automatic semantic fact checking, source freshness or authenticated reviewer identity. Those limits are disclosed in the separate source review and checker output.

5. **Missing final report/stale durable overview: corrected as reporting, with final release evidence still pending.** `FINAL_REPORT.md` now records the measured six-analyzer results and their misses, the 18-source net-text table, explicit provider/quality unknowns, host-by-host runtime evidence, independent review results, publication blocker and unimplemented original scope. Current STATUS/TASKS describe the final sweep/build stage and retain incomplete original acceptance. The report no longer describes the cost experiment as merely planned. It records the first final-snapshot packaging evidence separately from the still-needed frozen rebuild. The specific absence/staleness finding is closed; final sweep, empty-evidence correction, final rebuild/install and coordinator checks remain visible pending work rather than being silently counted as complete.

### Recommended precise acceptance states

| Requirement | State warranted by the checked evidence |
|---|---|
| P5.1 | **Partial / documented observation boundaries.** One real Codex CLI scripted-transport session plus precise source-backed limits; other native host runtime paths remain unexercised/documentation-only. Client/provider impossibility boundaries are allowed limitations; an unperformed native test is not proof a surface cannot work. |
| P5.2 | **Verified for the six shipped local detector categories on 34 independent synthetic cases.** The complete current evaluation still exactly equals the recorded result; broad semantics, actual routing selection and real-session accuracy remain unmeasured. No zero-recall result was removed or relabeled. |
| P5.3 | **Partially addressed by reproducible project-derived net text accounting; actual provider net effect unverified.** Zero and negative cases are measured under declared loads; provider usage, billing and downstream quality remain null. |
| P5.4 | **Quantified honest report present for the currently checked scope.** Update final artifact/sweep state before release; this reporting pass does not convert unmet product requirements into verified implementations. |
| P4.3 | **Verified procedural reviewed-content/source-mapping gate for the frozen public snapshot.** Independent review assesses sources; the gate rejects unreviewed changes and registry drift. No automated truth/authenticity guarantee. |
| Packaging/local site | **First final-snapshot local artifact/browser evidence recorded; exact final frozen rebuild remains pending at this checkpoint.** Independent package/browser reviewers own their detailed artifact/runtime evidence. |
| Public repository / GitHub Pages | **Blocked / not deployed.** The dated publication preflight documents failed routes. No remote success or public URL is inferred. |

The original product still does not have validated general prompt rewrites/application, automatic project-specific live skill/agent discovery/recommendation, all native host adapters, real-model task-quality preservation, representative semantic accuracy, actual provider net-cost evidence, or an exhaustive public-domain catalogue. The final report correctly leaves these open. The semantic exchange and better text benchmark are concrete progress; neither changes those limits by disclosure alone.

### Fresh verification identity and limits

The following checks were newly run for this correction review rather than inherited from earlier workers: semantic 19 tests, project benchmark 6 tests, docs 16 tests, real docs checker; direct report/segment/intent/judgment probes; module CLI plan/import; exact evaluation-result comparison; the complete-copy appended-claim mutation; and all 39 reviewed-public-file hash comparisons. The independent cost subreviewer reran the project benchmark and independently checked arithmetic/source/implementation hashes. No stage was declared passing from a prediction of its outcome.

| Checkpoint file | SHA-256 |
|---|---|
| src/context_xray/semantic.py | `74a609b20985ea9849874b5ea89f5041e16e5f0291b2d63d8033da5daea6eb8b` |
| src/context_xray/cli.py | `d0a6c607c87668ee49e17bcaa2af0e14fd4539052a9575f62ab6c065ec06ad08` |
| src/context_xray/evaluation.py | `4aeecee7fad593f14d0e7df4285768436d1b1f4ceec2ed1e3dd269b26ae016c8` |
| tools/benchmark_project.py | `aaedb15a0ce911c430fa0a805a878916a111d824bf0026ad6318e22e1ae84ca4` |
| tools/check_docs.py | `5d7ff23cb0c799d25002728d0a6291e95d12ba9cd0eb1b093de8aedcb77eeacd` |
| docs/reviewed-content.json | `f2eeaf0946190f6f5d8647529d34d2e23a2591c05059de1594cbd2c6f12a166b` |
| research/reviews/V03-docs-content.json | `e40e59cda50ca649914eda4a5e7b9eb504a43ef0c9843f13b7a60d943a7a4eec` |
| benchmarks/fixtures/project-net-cost.json | `06c78f9a64f5646b8246184a7727ae2711833dbbba51e7e25bd080f19197265c` |
| benchmarks/cases.json | `1bfc82f5e8b66f2393db3ae76fa178ee5860561ef9585f6213df8178f2401f94` |

These hashes describe the checked checkpoint, not a later empty-evidence fix or final package. The 257-test integrated worker/coordinator results and first final package/browser observations are documented in their own reports; this reviewer did not rerun the whole suite, real browser, package build, or public-network preflight in this addendum. Public external sources were independently reviewed by `docs_source_review`; this acceptance pass checked its exact approved snapshot rather than presenting that review as this agent's new browsing.

**Correction-review verdict:** the original five findings have been addressed in their bounded implementation/reporting scopes, with the newly discovered empty-evidence case, exact final rebuild and fresh final sweep still pending. Full original-product acceptance remains incomplete for the explicit reasons above. No new unearned accuracy or positive-savings claim was found; avoid phrasing that says P5.3 itself is “established” by redefining it as the text proxy. Prefer “partially addressed; actual provider net cost remains unverified.” Only the coordinator may mark tasks verified.

## Final tracked acceptance closure — 2026-11-29

This final note supersedes the pending empty-evidence, public-content approval and project-benchmark provenance items in the preceding checkpoint. Read the corrected `V04-final-sweep.md`, the corrected-snapshot section of `V02-packaging.md`, current independent public-content approval, delivery report and ledgers. Recomputed current public/benchmark fingerprints rather than reusing the earlier hashes. No production or public-content changes were made. Repeating the complete suite was unnecessary: the separate fresh sweep already ran the corrected 259-test suite, and the coordinator was running its final check.

**The empty-evidence production defect is closed.** The independent fresh sweep reproduced the failure through actual CLI analysis/plan/import, then checked the authored correction: four exact blank/whitespace literals successfully complete the flow, 22 nonmatching/invented variants fail, blank quotes against nonblank evidence fail, and new observations still require nonblank grounded text. Original files and destination sentinels remain intact; null usage/cost and experimental/unverified status remain. Its focused 21-test semantic suite and corrected 259-test whole suite pass, with the same three privileged file-symlink skips; real junction/NTFS-stream checks execute. These are the other reviewer's fresh results, not an invented additional run by this reviewer. Corrected semantic source identity is listed below.

**The corrected public snapshot and net-text provenance are current.** Fresh recomputation found zero mismatches across all 39 public files; the separate accepted factual approval binds the current manifest digest. The independent source reviewer specifically rechecked the exact-empty-evidence wording and correction without expanding the approval scope. All 18 embedded project source snapshots match their current source bytes/hashes, and all 15 implementation fingerprints match the current implementation. The three net estimates remain 0, -5,604 and -5,496. Earlier deterministic rerun/arithmetic checks remain applicable to those stable values; the refresh accurately records the changed implementation/public text. No provider billing or quality evidence has appeared, and `FINAL_REPORT.md` now correctly says P5.3 is partially addressed by the proxy.

**Corrected-source packaging has independent observed evidence.** The complete packaging verifier run `20261129T084015714057Z` passed after the empty-evidence fix, content approval, cost-provenance refresh and byte-preserving Git attributes. It checked exact safe archive/member inventories, RECORD hashes, current source/resources, zero during-run drift, wheel reconstruction from the sdist, outside-checkout isolated installation, installed commands and extracted-sdist docs checks. The wheel has 75 members/54 resource files; SHA-256 `b83bfeecaf0fcddf31cfa43d52112016d67ea1a9e1fc22e5f0ad541dc436e58f`. The sdist has 299 members/233 regular files; SHA-256 `aaf1720e8c7ef5016766109209fdb5da4cf948bd4603b2e0db08668dfb463054`. These identities describe that corrected-source evidence build. One immutable final package pass may embed the final builder prose; its exact hashes belong in machine outcomes/`dist/SHA256SUMS.txt`, avoiding a report that changes its own artifact hash. This remaining artifact freeze is not an unresolved production-code defect.

| Current corrected checkpoint | SHA-256 |
|---|---|
| src/context_xray/semantic.py | `60fee4a01e9b37724cbae10bd23debbd6b53c2440067f3fb907e7e11a606e864` |
| tools/benchmark_project.py | `71cc94f241a67f08eaeb95652edfa337b01136ac2e8bb955f9e48e78d2abdbc8` |
| tools/check_docs.py | `5d7ff23cb0c799d25002728d0a6291e95d12ba9cd0eb1b093de8aedcb77eeacd` |
| docs/reviewed-content.json | `d2aecad11baa5c6ca8e4e71f6890049e3e6d305e300d22122638d46c3f2eee29` |
| research/reviews/V03-docs-content.json | `d141b9e73626b5b35d3be206a449fea6d0dc35b65234d6ccec2eeec2f769db63` |
| benchmarks/fixtures/project-net-cost.json | `1a0ff861eb4bb44d735b4b2c2a076631b6487fd59540f6fa18fae17c6db22b7c` |

### Final criterion disposition

| Criterion | Final reviewed disposition |
|---|---|
| P5.1 | **Partial; retain unchecked for full original acceptance.** Verified narrow Codex scripted client transport and source-backed limitations exist. Other native runtime capture/equivalence and provider-final reconstruction are unverified. Precise observation limits are honest permitted boundaries; missing native experiments remain missing evidence. |
| P5.2 | **Verified in the explicit shipped local scope.** Six categories have published exact-label precision/recall on 34 independently authored synthetic cases, including all visible misses and null undefined precision. Broad/representative semantics and actual routing selection remain unmeasured. |
| P5.3 | **Partial; retain unchecked for actual provider net effect.** Reproducible project-derived declared-load accounting includes zero and negative cases and all stated optional text overhead. Provider usage/billing/net dollars and task-semantic quality remain unmeasured; the offline proxy does not satisfy those omitted measurements. |
| P5.4 | **Reporting requirement met for the evidenced delivery.** The quantified report distinguishes tested behavior, numbers, nulls, blocked publication and unimplemented scope. Reflect the final immutable artifact pass/ledger status when it completes. Honest reporting is not a waiver of the other requirements. |
| Public docs/skill synchronization and source review | **Verified procedural gate for the approved 39-file snapshot.** Appended/new content and manifest/approval drift fail. Source truth, freshness and reviewer identity are assessed procedurally, not automatically authenticated. |
| Local beta code/browser/package review | **No unresolved actionable production defect found in the reviewed scope.** Corrected-source package checks and independent browser/code/sweep results pass; exact last builder-prose artifact freeze remains an administrative release step. Other platforms/interpreters and hostile concurrent mutation remain outside the tested guarantees. |
| Public repository / release / GitHub Pages | **Blocked and unverified.** Failed authenticated network/UI routes are recorded. No public deployment, successful remote mutation or public URL is claimed. |
| Remaining original product scope | **Unmet/manual/documentation-only as recorded.** General prompt rewrites/application, project-specific live skill/agent discovery/recommendation, all native capture adapters, representative semantic validation, real-model quality preservation and universal catalogue completeness remain open. |

**Final acceptance-review verdict:** no unresolved production-code defect remains in this review's bounded scope after the independently verified empty-evidence correction. The first five findings and subsequent concrete correction are closed in their stated implementation/reporting scopes. The tested local beta can be reported as such once the immutable artifact pass finishes. Full original-request acceptance, real provider net-cost/quality evidence and public Pages delivery remain incomplete, and must not be reported as passes. Only the coordinator may update task verification states.
