# Contributing

Work on a focused change with a reproducible trigger and a clear expected result. Keep runtime code typed Python with small cohesive modules. Local analysis must remain offline: no implicit model calls, telemetry, third-party installation, or automatic host-context injection.

Use synthetic inputs or clearly labeled, redacted fixtures with provenance. Never commit credentials, private sessions, captured proprietary source, or generated user workbooks. Preserve per-call capture boundaries; file presence is not loading evidence and estimated text units are not provider usage.

## Local checks

Create your chosen development environment and explicitly install the declared development tools, for example `python -m pip install -e ".[dev]"`. From the checkout root, make `src` importable. PowerShell:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
```

In a POSIX shell use `export PYTHONPATH=src`. Then run:

```text
python -m unittest discover -s tests
python -m ruff check src tests tools
python -m mypy --strict src/context_xray
python tools/check_docs.py
python tools/package_assets.py --check
python -m build
```

If canonical public assets changed, run `python tools/package_assets.py` before the asset check/build and review the generated resource differences. Generated resources under `src/context_xray/resources/` copy canonical public assets; edit the originals in `docs/`, `plugin/`, and `benchmarks/` rather than editing resource copies. Build artifacts should contain product assets, not builder workflow state or private audit output.

Tests use stdlib `unittest`. Add a failing behavioral test before a nontrivial fix. Validate malformed and hostile external data at its boundary. For safe application, preserve explicit selection, regenerated proposal authority, stale-file checks, backups, and all-or-nothing preflight; disclose platform race and multi-file atomicity limits rather than claiming to remove them.

## Evidence and evaluation

For an external behavioral claim, record an exact source URL, retrieval date, confidence, version/scope, and limitations in [the evidence registry](docs/evidence.json). Prefer official documentation plus actual source or a reproducible experiment. A moving source branch is not proof of compatibility with an installed release. Update the [capability registry](docs/capabilities.json), affected skills, and relevant pages together. Copy the two canonical registries to `plugin/references/context-xray-audit/`; `tools/check_docs.py` checks this synchronization structurally, not factual truth.

Keep exact-label evaluation definitions explicit: analyzer, label, evidence spans, expected abstentions, and dataset provenance. Keep development cases separate from independently authored held-out cases. Publish support, false positives, false negatives, and undefined ratios honestly. Synthetic success cannot establish real-world semantic accuracy, provider dollar savings, or downstream quality. External judgments remain declarations unless independently validated.

Describe the problem, resulting behavior, and meaningful validation in the change request. Get an independent review for capture fidelity, application safety, source claims, and major behavior changes. A local site build or successful package build does not establish publication. See [updating sources](docs/updating.md) and [security reporting](SECURITY.md).
