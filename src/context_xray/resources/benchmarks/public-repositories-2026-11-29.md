# Five public-repository inventory experiments (2026-11-29)

Four repositories completed matched before/after measurements; CrewAI failed the unchanged whole-root inventory limit. All four completed cases naturally produced no eligible edits: **0 captured bytes and 0 estimated tokens removed (0%)**. CrewAI is unavailable measurement, not a fifth zero.

The [machine-readable result](public-repositories-2026-11-29.json) publishes full pins, per-segment counts/hashes, tool source hashes and all ten final operator/reviewer receipt hashes. This aggregate is authored from independently reviewed cases and awaits separate aggregate review.

## Method and results

Ten dedicated testing agents formed five operator/reviewer pairs. Five repositories were selected without replacement from a predeclared convenience pool of ten before outcomes, using seed `context-xray-public-ai-repositories-2026-11-29-v1`; this is not a representative sample. Each operator fetched a shallow pinned working tree and ran the actual shipped CLI. A distinct Codex subagent reviewed available evidence and every eligible proposal, authored an explicit selection and verified apply/after integrity. Candidate application code, dependency installs, submodules and provider keys were not used.

The permitted transform was only the shipped guarded removal of eligible adjacent identical plain instruction paragraphs. No duplicates were injected, no general rewrites substituted and no failed root narrowed to force success. All successful before/after captures used the same physical root, unchanged shipped limits, `--no-cache` and `--tool-output-limit 4000`. These are candidate-file inventories, not assembled provider requests.

| Repository | Result | Segments | Captured bytes before -> after | Estimated tokens before -> after | Raw findings | Eligible / accepted / applied | Gross reduction |
|---|---|---:|---:|---:|---:|---:|---:|
| crewAIInc/crewAI | Failed entry ceiling | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| stanfordnlp/dspy | Natural no-op | 1 | 9,438 -> 9,438 | 2,360 -> 2,360 | 0 | 0 / 0 / 0 | 0% |
| huggingface/smolagents | Natural no-op | 2 | 2,840 -> 2,840 | 711 -> 711 | 1 | 0 / 0 / 0 | 0% |
| pydantic/pydantic-ai | Natural no-op | 65 | 646,257 -> 646,257 | 161,596 -> 161,596 | 33 | 0 / 0 / 0 | 0% |
| deepset-ai/haystack | Natural no-op | 16 | 13,560 -> 13,560 | 3,393 -> 3,393 | 0 | 0 / 0 / 0 | 0% |
| **Four measured cases only** | **4 completed / 1 failed** | **84** | **672,095 -> 672,095** | **168,060 -> 168,060** | **34** | **0 / 0 / 0** | **0%** |

`utf8_bytes_div4_ceiling` estimates `ceil(UTF-8 bytes / 4)` separately per complete segment and sums those estimates. Do not divide concatenated bytes by four to reproduce 168,060. Original-byte snapshots, report/workbook bindings and no-op source hashes were checked. Percent denominators are the corresponding measured before totals; CrewAI has none.

The 34 raw findings are 20 exact-duplication observations, 13 routing/metadata results and one literal local-reference result, not 34 confirmed defects or editable proposals. Pydantic's reviewer accepted 32 bounded observations/parser abstentions and rejected one placeholder-derived metadata-defect interpretation. Smolagents' reviewer rejected an actionable stale-link interpretation because generated documentation routing was untested. Finding acceptance never authorized an edit.

## Full pins and reproduction

Tool: [Context X-Ray `5f3876cefb45a9420fd999e2bdb5f86252b75f64`](https://github.com/sandeshbagmare/context-xray/commit/5f3876cefb45a9420fd999e2bdb5f86252b75f64). Recorded environment: Python 3.14.8, Git 2.55.0.windows.5, Windows 11 10.0.26200. Per-subprocess timings are retained in receipts; they exclude agent reasoning and are not provider latency.

| Repository | Full pinned commit | Checkout qualification |
|---|---|---|
| crewAIInc/crewAI | [`8502fe6de08ecd9bc3de8f66d17da1a9a9cc97c1`](https://github.com/crewAIInc/crewAI/commit/8502fe6de08ecd9bc3de8f66d17da1a9a9cc97c1) | autocrlf=false; whole-root failure |
| stanfordnlp/dspy | [`644e1a93d52805fe19b796750e63e6590e2ae905`](https://github.com/stanfordnlp/dspy/commit/644e1a93d52805fe19b796750e63e6590e2ae905) | autocrlf=false; tracked bytes match Git blobs |
| huggingface/smolagents | [`474bb3314bb6b6e18d8a743f5f6582c06dd3b6e2`](https://github.com/huggingface/smolagents/commit/474bb3314bb6b6e18d8a743f5f6582c06dd3b6e2) | autocrlf=true; pristine CRLF checkout |
| pydantic/pydantic-ai | [`5e7fdb46008c8ad14b51427d0527014d9adb3a40`](https://github.com/pydantic/pydantic-ai/commit/5e7fdb46008c8ad14b51427d0527014d9adb3a40) | autocrlf=false, eol=lf, longpaths=true; ordinary symlink placeholders |
| deepset-ai/haystack | [`979c6fdd685fbf452edba594f7c5d5304b9c668b`](https://github.com/deepset-ai/haystack/commit/979c6fdd685fbf452edba594f7c5d5304b9c668b) | autocrlf=false; native EOL plus docs text attributes |

Use a fresh complete working tree at each pin, preserving the listed Windows Git/EOL/symlink behavior. Git commands used an empty command-scoped `core.hooksPath` and `GIT_LFS_SKIP_SMUDGE=1`. The normalized pin sequence is `git init`, `git remote add origin <clone_url>`, `git fetch --depth=1 --no-tags origin <full_sha>`, then `git checkout --detach <full_sha>`, with those Git settings on each command. JSON records URLs, pins and receipt hashes; exact argv/logs remain in ignored evidence.

From the pinned tool checkout, keep `$Raw` and `$Slot` outside `$ProjectRoot`:

```powershell
$env:PYTHONPATH = Join-Path $XrayRoot 'src'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:GIT_LFS_SKIP_SMUDGE = '1'
python -m context_xray analyze "$ProjectRoot" --output "$Raw/before" --no-cache --tool-output-limit 4000
# Stop on failure. Otherwise an independent reviewer reads the complete report/workbook
# and writes the shipped report-digest-bound selections.json with explicit proposal IDs.
python -m context_xray apply "$Raw/before/results.json" "$Slot/selections.json" --root "$ProjectRoot"
python -m context_xray analyze "$ProjectRoot" --output "$Raw/after" --no-cache --tool-output-limit 4000
```

Pydantic's successful commands used the identical Windows extended-length root syntax (prefix `\\?\`) before/apply/after; three omitted long paths were restored from the pin before baseline. CrewAI never reached selection/apply: both operator attempts exited 2; the unchanged second attempt was redundant, and a reviewer independently reproduced the failure. Do not reinterpret these failures as zero findings or savings.

## Limits

- **CrewAI:** supplemental metadata counted 56,370 entries against the unchanged 20,000 limit. No capture/report/workbook/findings/proposals/denominator exists; all unavailable metrics remain null.
- **DSPy:** one complete release-notes skill. Generic prose, referenced release checklists and dynamic expansion are outside named discovery.
- **Smolagents:** Windows case-insensitive recognition captured an API documentation `agents.md` page; all bytes remain counted. Captured checkout: 2,840 CRLF bytes versus 2,771 LF Git-blob bytes. Three runtime prompt YAML files were undiscovered.
- **Pydantic:** 39 symlink-mode paths became ordinary target strings; 17 captured placeholders contribute 191 bytes. Linked bodies were not resolved. Two named-pattern omissions are recorded in JSON. All 65 segments were machine-validated; LLM review covered finding evidence/frontmatter, not every body semantically. Initial failed streams were overwritten by a retry-label collision; status/return code survived.
- **Haystack:** ten literal `@AGENTS.md` references were not expanded; four versioned directories lack same-directory targets, but host resolution/inheritance was unobserved. Text attributes caused 11,284 CRLF-only worktree/object differences, including 22 extra bytes across eight captured paths.

Successful capture text was not truncated; some verbose inspection displays required bounded follow-ups. File presence does not establish host loading, runtime expansion, provider-final context or billed tokens. Exact source-byte no-ops establish preservation within their recorded boundary, not downstream adherence, semantic accuracy or answer quality. No eligible edit existed on which to exercise backup creation/restoration or stale selected-file rejection.

The ten testing agents performed LLM work. Local CLI analyze/apply makes zero model/network calls; **actual model/version, provider usage/billing/USD, agent and skill-load overhead, request-token savings, downstream quality and net operational savings remain unknown/null**. No overhead proxy or amortization scenario was declared. Zero gross reduction does not establish positive savings or zero experiment cost.

Private captures, third-party instruction text, transcripts, credentials and private absolute paths are omitted. Published hashes bind retained evidence without copying its corpus; rerun timestamps/workbook hashes differ. Procedural reviewer attestations are not cryptographic identity proofs. The aggregate requires separate review.
