# V02 independent code and security sweep

Reviewed 2026-11-29 by `final_code_review`, with an independent read-only capture subreview. Only this review file was written. Production code and existing tests were not edited by this reviewer. Inputs: AGENTS/STATUS/TASKS, architecture, SECURITY, prior reviews, connected capture/model/analyzer/change/report/cache/CLI/evaluation/semantic code, and targeted tests. Experiments used synthetic text and temporary directories on Windows with Python 3.14.8. No provider/model call, installation, private capture, or external write occurred.

What this change does: Context X-Ray imports one request or inventories candidate instruction files, analyzes their available text offline, and exports a review workbook. File changes require digest-bound selections and regeneration of a narrowly allowed duplicate removal.

## Findings reproduced before correction

### 1. High: analysis can overwrite its own input request

Affected paths: `src/context_xray/cli.py`, `_run` analyze branch (original lines 253–260) and `main` failure-status writer. Confidence: high; both cases independently reproduced using the public `main` entry point.

Create a temporary directory `d` and write `d/status.json` as:

```json
{"messages":[{"role":"user","content":"SYNTHETIC_INPUT_MUST_SURVIVE"}]}
```

Run `context-xray-audit analyze d/status.json --output d --no-cache`. It returns 2 and replaces the valid source request with `{"phase":"failed","schema_version":1,"error_type":"ValueError"}`. The running status is written before request import. Repeating with input `d/results.json` returns 0 and replaces the source request with the generated report. No backup or selection exists.

Small fix: reject aliases between the input and planned artifacts before any status or output write, including the exception-handler status write. Merely checking the output's suffix or link status does not detect ordinary same-file collisions. This is local data loss, not a remote exploit.

### 2. High: benchmark writes before the output safety checks

Affected paths: `src/context_xray/cli.py` benchmark branch and `src/context_xray/evaluation.py`, `benchmark` / `_write_result` (original lines 448–462). Confidence: high; reproduced with an actual Windows junction.

Create temporary directories `project` and `outside`, set `outside/benchmark.json` to a synthetic sentinel, and create `project/audit` as a directory junction to `outside`. Run `context-xray-audit benchmark --output project/audit/benchmark.json`. It returns 2 with `Output paths must not contain links or reparse points`, but `outside/benchmark.json` has already been replaced with benchmark JSON. Separately, `benchmark --output d/AGENTS.md` returns 2 for the JSON-extension rule after replacing that ordinary file.

`evaluation.benchmark` writes through `_write_result`; only after it returns does the CLI call its checked writer. Small fix: use the same validated destination policy before every benchmark write, or return the result and perform one checked write. Also review the public library entry point rather than only placing a late CLI check. No hostile concurrent filesystem mutation was needed.

### 3. Medium: repeated empty prompt fields cause quadratic work

Affected path: `src/context_xray/analyzers.py`, `_prompt_quality` (original lines 478–494). Confidence: high for measured behavior on this machine; timing values are observations, not portable performance guarantees.

This request is accepted by `parse_request` as one segment:

```python
request = {"messages": [{"role": "system", "content": "Task:\n" * 20000}]}
```

`analyze(parse_request(request))` recomputes `segment.text.splitlines()[index + 1:]` for every empty field. Measured runs with equivalent typed captures produced:

| Lines | Available text bytes | Analysis seconds | Findings |
|---:|---:|---:|---:|
| 2,500 | 15,000 | 0.4015 | 2,500 |
| 5,000 | 30,000 | 1.2100 | 5,000 |
| 10,000 | 60,000 | 5.3917 | 10,000 |
| 20,000 | 120,000 | 18.2614 | 20,000 |

The 120 KB input is far below the 8,000,000-byte importer cap. Small fix: split once and precompute the next nonempty line, so longer runs of blank lines also stay linear. This finding concerns local resource consumption from accepted untrusted text, not measured semantic accuracy.

### 4. Medium: valid Anthropic tool results with omitted content fail import

Affected path: `src/context_xray/capture.py`, tool-result content handling (original lines 248–251). Confidence: high for schema compatibility and local reproduction; no live Anthropic request was made.

```python
parse_request({"messages": [
    {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t1", "name": "noop", "input": {}}
    ]},
    {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1"}]}
]})
```

Observed error: `#/messages/1/content/0/content must be an array`. The [official Anthropic SDK parameter schema](https://raw.githubusercontent.com/anthropics/anthropic-sdk-python/main/src/anthropic/types/tool_result_block_param.py), retrieved 2026-11-29, marks `type` and `tool_use_id` required while `content` is optional. Small fix: parse content when present and preserve the remaining metadata opaquely, while continuing to reject malformed supplied content.

### 5. Low: legacy OpenAI function-call-only messages fail import

Affected path: `src/context_xray/capture.py`, chat assistant content check (original line 290). Confidence: high; this is a deprecated but supported schema shape, not a live host-compatibility claim.

```python
parse_request({
    "messages": [
        {"role": "assistant", "function_call": {"name": "noop", "arguments": "{}"}},
        {"role": "function", "name": "noop", "content": ""}
    ],
    "functions": [{"name": "noop", "parameters": {"type": "object"}}]
})
```

Observed error: `message requires content`. The [official OpenAI SDK assistant parameter schema](https://raw.githubusercontent.com/openai/openai-python/main/src/openai/types/chat/chat_completion_assistant_message_param.py), retrieved 2026-11-29, permits omitted content with either `tool_calls` or `function_call`. Small fix: validate the legacy call shape and allow that documented omission too.

### 6. Low: imported inventory provenance claims a local observation

Affected paths: `src/context_xray/report.py`, `_capture_provenance` (original lines 28–49), and the serialized-capture import boundary. Confidence: high; report mismatch only, with no filesystem authority escalation.

```python
capture = parse_request({
    "schema_version": 1, "environment": "generic", "level": "inventory",
    "segments": [{"id": "s", "kind": "instruction", "source": "AGENTS.md",
                  "text": "SYNTHETIC_IMPORTED_TEXT", "start_line": 1}],
    "limitations": []
})
report = build_report(capture, (), ())
```

The imported capture correctly says source paths are unverified and no original files were read. Its report nevertheless says `observation_method: candidate-instruction-inventory`, claims local UTF-8/BOM decoding, and states inventory text was read locally. Small fix: preserve the serialized-import origin when deriving observation metadata; an inventory level alone does not establish that this run read source files.

## Initial verification and scope

- Changes suite: 24 tests pass, one file-symlink permission skip. Actual junction checks ran.
- CLI adversarial suite: 24 tests pass before the new output findings; those tests did not cover these collisions or benchmark's earlier writer.
- Report suite: 17 tests pass, one file-symlink permission skip. Escaped embedded data, hardlink rejection, real junction rejection, selections and digest checks passed.
- Cache suite initially exposed a stale test fixture: an inventory capture was changed to `payload_complete=True`, which the strengthened model correctly rejects. A separate implementer changed the test to compare valid client-request records; independent reread and rerun: 14 tests pass. Production validation remains strict.
- Independent capture subreview: 31 tests pass, one file-symlink permission skip; both newly reported schema cases were outside those tests.

No additional reproducible arbitrary-read/edit bypass was found in the current canonical-proposal regeneration, selected-ID/digest checks, hardlink/junction handling, or evidence-matching cache path. This statement is bounded to reviewed cases, not an audited-security guarantee.

Known inventory depth exclusions and very large inventory/import round-trip limits were inspected as coverage limits; they are not presented as new remote exploits. Not checked here: browser click execution, hostile concurrent filesystem swaps, other platforms/interpreters, live host/provider requests, actual provider usage or billing, general semantic quality, or final rebuilt distribution bytes. Only the coordinator may mark the overall task verified.

Verdict before fixes: fix 1–4 before shipping; 5–6 are concrete compatibility/provenance corrections. Independent correction checks will be appended below.

## Independent correction review — 2026-11-29

**All six numbered findings are resolved in the reviewed source.** This section supersedes the earlier pre-fix verdict, without claiming final packaging, publication, universal host compatibility, or complete product acceptance.

1. The CLI now preflights analysis destinations before the first status write, and only writes failure status after that preflight succeeds. Repeating both original `status.json` and `results.json` probes returns 2, preserves exact input bytes, and leaves no additional files. File identity checks supplement resolved paths for Windows case aliases, hardlinks, and NTFS alternate streams. Active cache input is rejected; an unused cache directory with `--no-cache` remains usable. The expanded CLI suite exercised these branches, including a real junction and NTFS streams.

2. JSON destination validation and replacement now live in `artifacts.py`, shared by CLI and the public benchmark API. Both reject linked destinations and wrong extensions before computation or replacement; the CLI no longer writes benchmark output a second time. Repeating the actual junction experiment through both CLI and `evaluation.benchmark` leaves the outside sentinel unchanged. Repeating the `AGENTS.md` experiment preserves instructions. The final follow-up also guards consumed benchmark fixture identity, with a disposable fixture regression independently rerun.

3. `_prompt_quality` now splits text once, shares those raw lines with `_active_lines`, and advances a lookahead cursor without rescanning earlier lines. The original 20,000-line input produces the same 20,000 findings in **0.8087 seconds** in this reviewer's rerun, compared with **18.2614 seconds** before correction. The raw-line lookahead and call-count regression tests pass. The implementation's independent subreview also compared 5,000 synthetic cases against the prior behavior; this reviewer checked the changed loop and reran the analyzer suite rather than treating that report alone as verification.

4. Anthropic tool-result content is parsed only when supplied. The original omitted-content case imports successfully, preserves `type` and `tool_use_id` as opaque metadata, and does not invent tool text. Explicit malformed content still fails.

5. A validated legacy function call can supply the assistant-content omission exception. The original request imports successfully; malformed object/name/arguments cases still fail. A follow-up probe found that `function_call: null` alone had incorrectly supplied the omission exception; that was corrected and independently rerun. Null with actual assistant content remains accepted and preserved.

6. Capture records now have an explicit, validated `observation_method` with an `unknown` default. Local inventory and raw-request import set their actual method; serialized imports always become `supplied-capture-import`, even when supplied metadata claims a local inventory. The original report probe now states that no original files were read, gives an unknown timestamp scope, and makes no local UTF-8/BOM transformation claim. A follow-up malformed-field probe was also corrected: numeric/object/null/unknown observation declarations now fail validation before the safe import override.

Fresh independent checks on the corrected source:

| Check | Result |
|---|---|
| `python -B -m unittest discover -s tests -p test_analyzers.py -v` | 36 tests, success |
| `python -B -m unittest discover -s tests -p test_cli_adversarial.py -v` | 33 tests, success; actual junction and stream cases executed |
| `python -B -m unittest discover -s tests -p test_evaluation.py -v` | 20 tests, success, including final consumed-fixture guard |
| `python -B -m unittest discover -s tests -p 'test_capture*.py' -v` | 39 tests, success, one optional file-symlink permission skip |
| `python -B -m unittest discover -s tests -p test_report.py -v` | 19 tests, success, one optional file-symlink permission skip |
| `python -B -m unittest discover -s tests -p test_cache.py -v` | 14 tests, success after valid-fixture correction |
| Ruff on seven affected source modules and associated tests | Pass |
| Strict mypy on artifacts/CLI/evaluation/analyzers/capture/models/report | Pass, seven source files |

These commands used `PYTHONPATH=src` for tests. Changes-suite evidence remains the earlier 24-test run because later corrections did not modify `changes.py`. The whole-repository final gate, expanded semantic contract, later benchmark additions, final asset synchronization and rebuilt package checks belong to their separate reviewers/coordinator; this targeted review does not substitute for those gates.

**Corrected verdict: no unresolved blocking code/security finding in this reviewed scope.** The explicit race, filesystem-symlink permission, provider, browser-execution, platform and semantic-quality limits above remain.
