# Context X-Ray Audit

Inspect instruction text and exported client requests locally, review evidence in an offline workbook, and apply explicitly selected duplicate-removal proposals. The Python CLI makes no model calls and does not install host integrations while running. The workbook uses minimal local JavaScript for review selections and export.

**Bounded beta:** candidate files, partial traces, and client requests are different observation boundaries. An inventory cannot prove a host loaded a file; a client body cannot reveal provider-final context. Semantic findings are experimental candidates. Counts use a named text estimate, and provider savings or quality remain unknown without evidence.

## Quick start

Requires Python 3.11 or newer. From the source checkout, either install explicitly with `python -m pip install .` or run through `src` without installation. In PowerShell:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m context_xray detect .
python -m context_xray analyze . --output audit
```

In a POSIX shell, prefix a source-checkout command with `PYTHONPATH=src`. After installation, `context-xray-audit` is the console equivalent of `python -m context_xray`.

Open `audit/workbook.html` locally to inspect findings and their evidence. `audit/results.json` contains the machine-readable report. Local inventory analysis is useful before you have a request export, but it measures only candidate files.

To inspect the included redacted Codex transport fixture:

```text
context-xray-audit capture benchmarks/fixtures/codex-0.172.0-redacted-request.json --environment codex --output capture.json
context-xray-audit analyze capture.json --output request-audit
```

That fixture came from a scripted loopback receiver; no real model ran. To inspect your own client export, substitute its path and consult the [environment guides](docs/environments/index.md). Keep each request separate and read the emitted capture limitations.

## Review, then choose

The workbook exports a selection file; it does not apply edits. To apply eligible proposals after reviewing them:

```text
context-xray-audit apply audit/results.json selection.json --root .
```

The CLI validates selections and current files before writing. Only eligible repeated instruction paragraphs can receive automatic removal proposals. Other recommendations need manual judgment. See [analyzers](docs/analyzers.md), [limitations](docs/limitations.md), and [security](SECURITY.md).

External semantic review is a separate, optional handoff:

```text
context-xray-audit semantic-plan audit/results.json --max-usd 1 --output review-plan.json
context-xray-audit semantic-import judgments.json --brief review-plan.json --output validated-judgments.json
```

`semantic-plan` prepares a brief without calling a model or spending the declared budget. The budget is a ceiling, not a provider estimate. `semantic-import` validates externally supplied declarations; it does not verify their truth or provider billing. Obtain an estimate and invoke any external reviewer explicitly outside the CLI.

The brief includes all captured text segments by default, with provenance and content hashes, even when the local analyzers found no issues. Repeat `--segment-id ID` to restrict captured text and pass `--intent-baseline "the intended behavior"` when reviewing intent drift. Finding evidence remains available for adjudication. Review the brief before sending it elsewhere: it contains the selected captured text. An external reviewer can return new observations with exact segment quotes; imported judgments remain experimental declarations and never authorize edits. See the [review exchange format](docs/analyzers.md#optional-external-semantic-review).

For published labeled cases and a local benchmark:

```text
context-xray-audit evaluate --cases benchmarks/cases.json --output evaluation.json
context-xray-audit benchmark --output benchmark.json
context-xray-audit regression baseline.json candidate.json --tolerance 0
```

Synthetic exact-label results describe their cases, not production semantic accuracy. Regression needs paired quality artifacts; missing evidence cannot establish improvement.

## Optional phase skills and reference

The portable bundle has seven phases: capture, analysis, contradiction review, routing review, optimization, reporting, and regression. Select and copy skills manually, preserving their shared registry references, or load the portable Claude plugin for a chosen session. [Installation](docs/installation.md) gives the layout. Description text may enter a host's catalogue before invocation and has its own overhead. No default live hooks or native JavaScript/TypeScript capture adapter are included.

Read the [local documentation site](docs/index.html), [techniques](docs/techniques.md), [dated tools and sources reference](docs/reference.md), and [refresh process](docs/updating.md). The shared [capability registry](docs/capabilities.json) distinguishes implementation from testing and blocked or documentation-only paths; the [evidence registry](docs/evidence.json) records sources, retrieval dates, confidence, and limits. The documentation gate detects unreviewed content drift against an independently reviewed snapshot; independent source review establishes truth. This catalogue is bounded, and public deployment is unverified.

Contributions: [CONTRIBUTING.md](CONTRIBUTING.md). License: [MIT](LICENSE).
