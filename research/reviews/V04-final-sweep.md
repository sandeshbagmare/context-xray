# V04 fresh final adversarial sweep

Date: 2026-11-29. Reviewer: `fresh_final_sweep`, with an independent read-only measurement subcheck by `final_metrics_check`. Neither reviewer authored the production implementation, corpus or measured experiment. Only this report was written by this reviewer. Synthetic probes used disposable directories under ignored `.verification/`; they did not modify source, tests, corpus or user files. No model/provider/network calls were made.

What this change does: Context X-Ray Audit imports one bounded request or inventories candidate instruction files, runs six offline local checks, and exports a review workbook. It applies only explicitly selected, regenerated adjacent duplicate removals, and can exchange experimental external semantic judgments without granting edit authority.

## Review boundary

Read `AGENTS.md`, the original request, current architecture, final report, status/tasks, prior V02 code/acceptance/browser/package reviews and V03 factual/content review. Traced the connected CLI, JSON artifact writer, capture/model validation, report, semantic exchange, cache and selected-apply paths. Prior findings were read to avoid relabeling resolved defects as new discoveries. Expected use is a developer running a local offline CLI on one workspace, not mutually hostile concurrent writers.

The fresh sweep found one actual integration defect, reported immediately and independently rechecked after its author corrected it. The corrected runtime, public-content gate, refreshed benchmark and synchronized resources now have no unresolved actionable finding in the tested scope. Rebuilt-package verification is a separate reviewer-owned gate; its final state must not be inferred from passing source tests.

## Finding 1: valid blank-skill findings could not enter semantic review — corrected

**What this is:** The routing analyzer validly records an empty or whitespace-only skill as missing required metadata. Its evidence is the exact captured literal, including an empty string for an empty file.

**Problem reproduced:** Create `.agents/skills/empty/SKILL.md` containing zero bytes. Real subprocess `python -B -m context_xray analyze <project> --output <audit> --no-cache` exits 0 with one routing finding whose evidence text is `""`. Then `python -B -m context_xray semantic-plan <audit>/results.json --max-usd 0 --output <brief>.json` exits 2 with `finding evidence text required`. The valid analyzer/report output could not reach the advertised optional review path. This is a cross-component defect, not a general-semantic limitation.

**Small correction reviewed:** Existing finding evidence accepts literal strings, including blank text. Imported judgments may use a blank quote only when it equals an entire original evidence passage. Nonblank quotes still have to occur literally in that finding's evidence. Newly discovered observations still require a nonblank exact quote from a selected, hash-bound segment. No file-edit authority, model call or cost verification was added.

**Independent correction evidence:** Actual CLI analysis → plan → import passes for four independently chosen file contents: `""`, `" \t\r\n"`, `"\n\n"`, and `" \t "`. The imported judgments preserve the exact literal, unknown usage/cost stays null, experimental/unverified status remains, and the original files stay byte-identical. Twenty-two nonmatching blank or invented evidence variants are rejected with existing destination sentinels preserved. Four blank quote variants against a nonblank `Task: TODO` finding are rejected. New-observation imports with any of the four blank literal quotes are rejected. The 21-test focused semantic suite passes, including the author's actual-subprocess regression.

## Fresh cross-component probes

- All 34 published heldout cases were independently composed through typed capture → configured analyzer → report → `prepare_review`; none failed. Fixture files were created only in disposable probe directories.
- A real CLI request with opposite rules in system/developer segments produces zero local findings, as expected for the conservative local rule. Its semantic plan nevertheless retains both full selected segments, identities/hashes and an explicit supplied intent baseline. A new grounded contradiction candidate imports as experimental with null declared usage/cost. Stale report identity, forged quote and wrong content hash each exit 2 and preserve an existing output sentinel.
- A real CLI two-file duplicate inventory produces two proposals. A forged replacement with a freshly recomputed report digest is rejected without changing either file or creating backup/temp files. Accepting one real proposal changes only that target; the other retains exact original bytes. One exact original-byte backup remains. Replaying the selection fails stale-file validation.
- An unchanged cache entry is reused while the analyzer is patched to raise if called. Forged literal evidence, a duplicate finding ID and a boolean schema version each cause offline recomputation to the exact expected findings. Creating a previously missing referenced file changes the key and removes the stale-reference finding. Role and configuration changes produce distinct keys.
- The full existing adversarial suite exercises malformed/duplicate/nonfinite JSON, file/output aliases, junctions and NTFS streams, digest/decision-ID consistency, unknown selections, exact-evidence cache validation, write failures and rollback. Those tests passed in this reviewer's fresh complete run; passing them is bounded evidence, not a proof against every filesystem race.

## Measurement and cost challenge

The independent measurement subreview recomputed the original benchmark and full heldout evaluation, rather than trusting their stored summaries. The synthetic before/after case reproduces 71 removed bytes and 17 named text-estimate units; unchanged input is zero. Evaluation equals the entire published result, including dataset hash `1bfc82f5e8b66f2393db3ae76fa178ee5860561ef9585f6213df8178f2401f94` and visible false negatives.

| Analyzer | TP | FP | FN |
|---|---:|---:|---:|
| Exact duplication | 6 | 0 | 1 |
| Lexical contradiction | 2 | 0 | 2 |
| Stale reference | 1 | 0 | 0 |
| Oversized output | 1 | 0 | 0 |
| Routing metadata | 2 | 0 | 0 |
| Structural prompt quality | 0 | 0 | 2 |

Undefined prompt-quality precision stays null. Small synthetic precision/recall is not relabeled production or semantic accuracy. The paired quality example exactly reproduces its stored `regressed` result and keeps overall quality `not_measured`.

At the first reviewed project-benchmark snapshot, all stable fields reproduced exactly. All 18 embedded source texts, UTF-8 sizes and hashes matched their current inputs, as did the 15 recorded implementation hashes. Independently recalculated reduction/overhead/net rows were 0/0/0; 0/5604/−5604; and 108/5604/−5496. Fifty-two is the smallest nonnegative breakeven under the explicitly one-time-overhead assumption. Recurring overhead remains negative per request. Provider tokens, billing, net dollars and task-semantic quality stay unknown. The controlled duplicate is openly labeled; load/rendering assumptions and excluded wrapper/report/history/media costs are disclosed.

The later blank-evidence correction changed `semantic.py`, and simultaneous public semantic wording changed review-bound inputs. This review reported the stale recorded semantic implementation hash to the coordinator instead of treating the earlier equality as current evidence. After the author refreshed the experiment, this reviewer reran the actual project benchmark and verified exact equality of every stable field against the refreshed artifact, excluding only `elapsed_local_seconds`. The 18 snapshots and 15 implementation identities are current; all three net values remain 0, −5604 and −5496. Final refresh hashes are recorded below.

## Fresh commands and results

Commands use the repository interpreter, `PYTHONPATH=src` for tests, and Python bytecode disabled.

| Command/check | Observed result |
|---|---|
| Initial `python -B -m unittest discover -s tests -v` | 257 tests, OK; 3 optional file-symlink privilege skips |
| Post-correction `python -B -m unittest discover -s tests -q` | 259 tests, OK; 3 optional file-symlink privilege skips |
| `python -B -m unittest discover -s tests -p test_semantic.py -v` | 21 tests, OK |
| `python -B -m ruff check .` after correction | All checks passed |
| `python -B -m mypy` after correction | Success, 14 application modules |
| `test_project_benchmark.py` (independent measurement subreview) | 6 tests, OK |
| `test_evaluation.py` (independent measurement subreview) | 20 tests, OK; junction test executed |
| Initial `python -B tools/check_docs.py` | Passed reviewed-content, registry and link checks |
| Later check during active semantic-content refresh | Correctly refused a manifest not yet bound by the independent approval |
| Later `python -B tools/package_assets.py --check` during refresh | Correctly reported changed canonical semantic docs/skill and manifest copies |
| Final `python -B tools/check_docs.py` after approval | Passed current manifest, independent approval, registries and links |
| Final `python -B tools/package_assets.py --check` | Package assets match canonical files |
| Final independent `run_benchmark(Path.cwd())` | Exact stable-field equality with refreshed published result; only timing excluded |
| Final 14-module hash-map check | Matches the post-correction 259-test snapshot exactly |

The post-correction complete suite ran 259 tests in 27.060 seconds. Actual Windows junction and NTFS-stream tests executed; unavailable privileged file-symlink creation is disclosed by the three skips. Aggregate SHA-256 over the sorted compact JSON map of the 14 application-module SHA-256 hashes is `ac518ebc489368d7c308cb730de5e03cbb9ff8fac9e41fb6d32d479cc18d6655`. Corrected `src/context_xray/semantic.py` SHA-256 is `60fee4a01e9b37724cbae10bd23debbd6b53c2440067f3fb907e7e11a606e864`.

## Remaining original acceptance versus beta defects

These remain original-scope or evidence gaps even when code/package gates pass:

- P5.1: the Codex scripted loopback is a client-transport observation with no real model. Other hosts' source/documentation boundaries are not live native capture/equivalence experiments. No provider-final reconstruction is established.
- P5.2: measured for the six narrow local categories on 34 synthetic heldout cases. Broad contradiction, intent-drift, routing-selection quality and representative production accuracy remain unvalidated.
- P5.3: reproducible declared-load net text proxy, zero and negative cases exist. It is not measured provider billing/net savings or proof that an edit preserves task-semantic quality.
- P5.4: the current final report correctly distinguishes numbers, nulls, unimplemented features and unavailable evidence. Coordinator ledger/acceptance closure must use final evidence rather than the earlier in-progress snapshot.
- General prompt rewriting/application beyond selected eligible duplicates, project-specific live ecosystem discovery/recommendation and native host adapters remain manual, unimplemented or documentation-only. The dated catalogue does not establish universal completeness.
- Public GitHub/release/Pages deployment remains unverified. This reviewer did not repeat network/authentication probes or infer public success from local artifacts.

Those disclosed omissions are not new code bugs, but neither disclosure nor passing local tests satisfies them. Final local beta review must not become a full-original-request acceptance claim.

## Final integration recheck and verdict

After the coordinator signaled the corrected content/measurement/resource freeze, this reviewer reran only the changed gates. The complete 259-test source suite was not redundantly repeated: all 14 application-module hashes still match the exact post-correction suite snapshot above. Current docs checks and canonical package-asset checks pass. The final project benchmark was recomputed from current inputs, with every stable field equal to the published result; only the explicitly variable `elapsed_local_seconds` fields were excluded.

| Current reviewed artifact | SHA-256 |
|---|---|
| Independent public-content manifest `docs/reviewed-content.json` | `d2aecad11baa5c6ca8e4e71f6890049e3e6d305e300d22122638d46c3f2eee29` |
| Synchronized resource `asset-manifest.json` | `730003dc48d367c0ba713a8b387df6619c81988782098dc1a5705c66e9fe9a84` |
| Final project-cost machine result | `1a0ff861eb4bb44d735b4b2c2a076631b6487fd59540f6fa18fae17c6db22b7c` |
| Final project-cost Markdown report | `42dd1e09f758326c24a20035de264194e2c78a05ef54ea9b9fab5d4cf25db124` |

**Verdict: clear for the bounded local beta within this reviewed scope. No unaddressed actionable finding remains in the corrected runtime, CLI exchange, cache, selected apply, measurement honesty, reviewed public content or synchronized resources.** The original-product omissions listed above remain unfulfilled, not waived. The coordinator retains the final builder-prose/ledger update and immutable archive rebuild gate; exact final wheel/sdist checks are the packaging reviewer's responsibility, not a claim made by this source review. The separately reviewed browser correction was reported closed by the coordinator; this reviewer did not rerun Chromium.

Not checked: real-provider requests/usage/billing or answer quality, live native integration on every host, every current external source, hostile concurrent filesystem swaps, other operating systems/interpreters, or exact final rebuilt wheel/sdist bytes (owned by the packaging reviewer). This review supplies local adversarial evidence, not a general security certification or complete product acceptance.
