# Install and run locally

Context X-Ray Audit is a Python CLI. Its distribution and command are `context-xray-audit`; its module is `context_xray`. The offline review workbook uses a small amount of local browser JavaScript for selections and export. Analysis runs in Python.

Clone the public repository to create a source checkout:

```text
git clone https://github.com/sandeshbagmare/context-xray.git
cd context-xray
```

Requires Python 3.11 or newer. From a source checkout, install into your chosen environment explicitly:

```text
python -m pip install .
python -m context_xray --help
```

Alternatively, install a locally built wheel by passing its actual filename to `python -m pip install`. These are user-operated installation steps; Context X-Ray Audit does not install dependencies, third-party plugins, or host skills while running. Installing from source may require your packaging tools to obtain the declared build dependencies. No PyPI publication is implied. The Python requirement and build backend are declared in the checkout's `pyproject.toml`.

To build an sdist and wheel from the checkout, first synchronize the public package assets and then invoke your explicitly installed build frontend:

```text
python tools/package_assets.py
python -m build
```

The build writes distributions into `dist/`. Install the chosen wheel with its actual filename, then verify `python -m context_xray --help` from a directory outside the source checkout. Synchronization is a builder command; the installed audit CLI does not copy skills into host directories or run this builder workflow. If the build frontend is not installed, select and install the declared development tools yourself before building.

Before release, run `python tools/check_docs.py` in the source checkout. It requires a current reviewed-content manifest and separately authored source-review record, then checks public-file hashes, local links and registry references. It detects unreviewed content drift; independent source review establishes truth. The source checkout is required even when invoking its `check-docs` module command; a standalone wheel does not supply this builder check. See [updating](updating.md).

To run directly from a source checkout without installing, expose `src` on Python's import path. In PowerShell:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'src')
python -m context_xray --help
```

In a POSIX shell:

```sh
PYTHONPATH=src python -m context_xray --help
```

Use `python -m context_xray` in place of `context-xray-audit` in the following examples if the console command is absent from your environment's `PATH`.

```text
context-xray-audit detect .
context-xray-audit analyze . --output audit
context-xray-audit capture request.json --environment generic --output capture.json
context-xray-audit analyze capture.json --output request-audit
```

The first analysis inventories candidate local instruction files. It does not establish which files a host loaded. The request example imports a JSON artifact you deliberately exported; it does not attach to a running host. Keep each model call separate. See [capture boundaries](environments/generic.md) before interpreting a request artifact.

The console help is the exact option reference for your installed version. Keep audit output outside a public site directory: captured requests, workbooks, and cached content can contain private source or conversation text. Open the generated HTML workbook locally, review the evidence, and export selections before using the separate `apply` command. An exported selection does not edit files.

## Optional phase skills

Run the CLI without installing any host skills, or select the phase skills you need from `plugin/skills/` in the source distribution. Installation is always an explicit manual choice. Follow the [environment guide](environments/index.md) for your host and retain each skill's supporting references. Loading descriptions into a host's skill catalogue can consume context even before invocation; measure that overhead separately from the invoked skill body. A skill directory on disk is inventory evidence, not proof that the host discovered or invoked it.

Each skill links to the same supporting registry directory. If you copy selected skills into a host's `skills/` directory, also copy `plugin/references/context-xray-audit/` into a sibling `references/context-xray-audit/` directory. For example, chosen folders in `.agents/skills/context-xray-capture/` need `.agents/references/context-xray-audit/capabilities.json` and `evidence.json`. Preserve the skill folder names and relative layout. The copies are byte-identical to the canonical [capability](capabilities.json) and [evidence](evidence.json) registries; a release update should replace them together. Copying only `SKILL.md` loses required evidence references.

The portable Claude plugin manifest is in `plugin/.claude-plugin/plugin.json`. It ships phase instructions and reviewer briefs; it registers no live capture hook or native mod. Host-native JavaScript/TypeScript adapters are outside this Python implementation.

## Evidence and status

Updated 2026-11-29. Packaging instructions follow the [PyPA packaging tutorial](https://packaging.python.org/en/latest/tutorials/packaging-projects/) (high confidence for the documented packaging mechanism; installation into each user's environment still needs a local check). Host discovery and skill-loading qualifications are recorded in [E-SKILLS, E-BOUNDARY, and E-PACKAGING](evidence.json). See [C-LOCAL, C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](capabilities.json) for implementation and verification status, and [limitations](limitations.md) for remaining gaps.
