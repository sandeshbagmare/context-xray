# V02 — final packaging verification

Independent packaging verification, 2026-11-29. The first frozen evidence run passed at 08:31:40–08:32:07 UTC. A final rebuild is still needed after builder reports/ledgers settle. The earlier missing `SECURITY.md` and `CONTRIBUTING.md` sdist selection is fixed; the new CI workflows and `tools/benchmark_project.py` are included.

The repeatable verifier is the ignored `.verification/verify_packaging.py`. It synchronizes canonical assets, checks the generated manifest, runs the existing conventional local setuptools backend offline with `python -m build --no-isolation`, and requires the build frontend's wheel-from-sdist stage. It records timestamped command logs, selected source hashes, archive inventories and machine-readable outcomes under ignored `.verification/packaging-run/`.

The run used CPython 3.14.8 / Windows AMD64, build 1.6.1 and the explicitly imported project-local setuptools 79.0.1 backend. All commands used no-index/no-dependency installation and no build isolation downloads. The frontend log confirms that the wheel was built from the newly created sdist. No downloads, global installs, or publication occurred.

| Artifact | First evidence run |
|---|---|
| Wheel | 180,894 bytes; 75 members; SHA-256 `7e9465febd1a78afff9b8b7d92d7f95d4efed269fa709765339c6456f16be139` |
| Wheel RECORD | 74 matching SHA-256/size rows plus the required blank self row; exact member coverage; CRC passes |
| Resources | 54 files including manifest; all canonical/generated/wheel bytes and manifest digests agree; hidden plugin metadata and `py.typed` present |
| Sdist | 502,950 bytes; 297 members; 231 regular files (223 selected sources plus eight generated metadata files); SHA-256 `0bc3617c4d530fe7d60eb2bb2bf03c97d780659de16bf206b50cecb7b7dd05b8` |

Exact independent source/member allowlists passed. There were no unsafe tar/ZIP paths, duplicates, case collisions, links, special entries, encrypted ZIP entries, denied private/build/cache filenames, or compiled files. Package metadata matched the version, license, purelib tag and console entry point; the only dependency requirements were the exact three pinned optional development requirements. Archive filenames and hashes establish selected bytes, not comprehensive content redaction.

Both `tools/check_docs.py` and source CLI `check-docs` passed from a fresh manually reconstructed temporary sdist tree outside the checkout. A new isolated venv and working directory outside the checkout imported only the installed package and found the bundled corpus. Installed Python module/resource bytes matched the wheel. Installed help, detect, evaluate, benchmark and analyze all exited zero with empty stderr. Evaluate covered 34 published cases; the default benchmark ran two synthetic projects with zero model calls; analysis reported one finding, wrote completed report/status/workbook artifacts and preserved its synthetic input. Installed `check-docs` exited 2 with the documented source-checkout requirement. Temporary venv/input trees were removed. Focused packaging tests passed all seven tests. Final canonical resource check passed and no selected source changed during this run.

Machine evidence: ignored `.verification/packaging-run/20261129T083140058611Z/outcomes.json`, complete per-command stdout/stderr logs, exact selected-source SHA-256 map and artifacts. Build stderr contains informational missing-extension/pruned-directory warnings and bytecode-disabled notices; there are no namespace-package ambiguity warnings.

## First-run integration finding

The first check found that `git check-attr` reported `text=auto eol=lf`, while several canonical benchmark JSON/Markdown inputs and their generated resource copies contained CRLF bytes. Attributes do not rewrite the existing worktree; later Git conversion could have invalidated byte-bound manifests. The coordinator changed `.gitattributes` to `* -text`, explicitly preserving the reviewed bytes across platforms, and added it to the sdist. The final verifier will require both that member and unset text attributes on representative source/resource paths. The coordinator will additionally compare staged Git blobs to worktree bytes. No canonical source or attribute edits were made by this reviewer.

## Corrected-snapshot verification

After the semantic empty-evidence fix, final benchmark provenance, reviewed public-content update, and byte-preserving Git attributes, the complete verifier passed again at 08:40:15–08:40:34 UTC. Evidence is under ignored `.verification/packaging-run/20261129T084015714057Z/`.

| Artifact | Corrected-snapshot result |
|---|---|
| Wheel | 181,175 bytes; 75 members, 74 passing RECORD hash/size rows, 54 resource files; SHA-256 `b83bfeecaf0fcddf31cfa43d52112016d67ea1a9e1fc22e5f0ad541dc436e58f` |
| Sdist | 519,403 bytes; 299 members, 233 regular files (225 selected sources plus eight generated metadata files); SHA-256 `aaf1720e8c7ef5016766109209fdb5da4cf948bd4603b2e0db08668dfb463054` |

All exact member, path, CRC, RECORD, metadata, source/resource byte and installed-byte checks passed. `.gitattributes` is now in the sdist and representative Git `text` attributes are unset. Both source-archive documentation checks pass with the accepted independent review record. The wheel was reconstructed from the sdist. A fresh outside-checkout isolated install again completed import/help/detect/evaluate/benchmark/analyze, with the documented installed `check-docs` limitation, 34 evaluation cases, two default synthetic benchmark projects, zero model calls, and unchanged analysis input. Seven packaging tests passed. The final resource check passed and selected-source drift was empty during the run. Root `dist/` remains untouched pending final builder prose integration.

The exact build snapshot is authoritative. This report is itself selected into the sdist, so writing its artifact hashes after the build necessarily creates a later builder-document revision. A final frozen rerun will embed this evidence report and final ledgers; its final artifact hashes belong in the ignored machine outcomes rather than creating a self-referential report/hash cycle. That revision must be distinguished from runtime source/resource drift. Other Python/platform combinations, comprehensive dependency vulnerability analysis, and content-level redaction of every selected public input are outside this packaging check.
