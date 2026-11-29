# I08 — bundled setuptools backend source and integrity review

Reviewed 2026-11-29. Independent review; only this repository report was written. No archive code was imported or executed, no archive was extracted, no package was installed, and no build was attempted. Archive inspection used the local CPython executable with `-I -B` and stdlib `zipfile`, `hashlib`, `csv`, `email`, and path utilities. The later packaging-code tests created and cleaned temporary synthetic fixture directories.

**Result:** the checked bytes support using this local wheel as input to an explicit offline build-backend trial. Its outer wheel manifest is internally consistent and its whole-file SHA-256 matches the official PyPI release record. This is not an authenticity guarantee, a vulnerability audit, or evidence that Context X-Ray builds successfully with this backend. Functional build/install verification remains separate.

## Artifact and outer wheel checks

Local path: `C:/Users/bagma/AppData/Local/Programs/Python/Python314/Lib/test/wheeldata/setuptools-79.0.1-py3-none-any.whl`.

Observed interpreter: Python `3.14.8`, CPython tag `v3.14.8:8e6e75d`, Windows AMD64. The artifact's location is consistent with a CPython test fixture; local installation provenance was not independently authenticated.

| Check | Observed result | Confidence |
|---|---|---|
| Whole archive | 1,256,281 bytes; SHA-256 `e147c0549f27767ba362f9da434eab9c5dc0045d5304feb602a0af001089fc51` | High, local bytes |
| ZIP inventory | 514 file members, no directory entries; 4,348,283 uncompressed bytes | High, local bytes |
| Actual member paths | No absolute, rooted, drive-qualified, UNC, `..` component, backslash, colon, or NUL paths; no duplicate names or case-fold collisions | High for these checks |
| Links and special entries | No Unix symlink or other special-file modes; no encrypted entries | High for ZIP metadata; no extraction performed |
| Authoritative wheel RECORD | `setuptools-79.0.1.dist-info/RECORD`: 514 unique rows; all 513 non-self entries have matching SHA-256 and byte length; the self row has empty hash/size | High, full comparison |
| Coverage | No non-directory archive member omitted from the outer RECORD; no RECORD path missing from the archive | High, full comparison |
| CRC | `ZipFile.testzip()` returned `None` after reading all entries | High for ZIP consistency |
| METADATA | Metadata-Version `2.4`; Name `setuptools`; Version `79.0.1`; Requires-Python `>=3.9`; 51 Requires-Dist lines, all conditioned on extras; no unconditional base requirement | High, parsed local metadata |
| WHEEL | Wheel-Version `1.0`; Generator `setuptools (79.0.1)`; Root-Is-Purelib `true`; Tag `py3-none-any` | High, local metadata |

The expected outer RECORD exception is its own blank hash/size: it cannot hash itself. The [PyPA wheel specification](https://packaging.python.org/en/latest/specifications/binary-distribution-format/#the-dist-info-directory) requires hashes for ordinary members and defines METADATA/WHEEL/RECORD. Matching metadata and a broad Python tag do not establish tested Python 3.14 compatibility.

The [official PyPI file details for setuptools 79.0.1](https://pypi.org/project/setuptools/79.0.1/#files) publish the same wheel SHA-256. The release date is 2025-04-23; the page records no release provenance and no Trusted Publishing for that upload. This is additional publication-record corroboration, not an independent code audit or signed provenance chain. The wheel is an older locally available release; this review does not recommend calling it the latest release.

## Embedded vendored RECORD distinction

The archive also contains 16 `setuptools/_vendor/*.dist-info/RECORD` files. These are embedded historical manifests, and all their actual bytes are covered by the passing outer RECORD. They are not 16 additional outer wheel manifests.

Every embedded row was also examined with paths resolved relative to `setuptools/_vendor`, without reading the filesystem or extracting those paths. Across 331 rows, all 218 present non-self files have matching recorded hashes and sizes; 16 self rows have blank fields. Another 97 listed paths are absent: 96 `.pyc` entries and one `../../bin/wheel`. No present file has a hash or size mismatch. Therefore a claim that every embedded manifest has complete member coverage would be false. The `../../bin/wheel` string is embedded CSV text, not an actual ZIP member; the outer archive contains no traversal member.

## Packaging guidance and actual source

Sources were retrieved on 2026-11-29. The current official user guide identifies itself as setuptools 84.2.1; requested version-specific `v79.0.1` documentation URLs were unavailable. To avoid assuming current documentation describes every old-version detail, relevant behavior was checked in the bundled 79.0.1 source and the corresponding upstream tag. Current maintained source was also inspected for the central package-data paths. Documentation, maintained implementation, published artifact metadata, and local byte experiments provide different evidence kinds; the official pages and implementation are largely the same maintainer ecosystem, not independent reviewers.

| Question | Evidence and implication | Confidence |
|---|---|---|
| Backend declaration | The [official pyproject guide](https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html) documents `[build-system]`, its `requires`, and `build-backend = "setuptools.build_meta"`, with standard project metadata under `[project]`. Declare build requirements explicitly and record the actual resolved backend version used in offline validation. | High for documented interface |
| Package-data defaults | Bundled `setuptools/config/pyprojecttoml.py:122`–129 sets `include-package-data` to true unless already specified. The [79.0.1 tagged source](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/config/pyprojecttoml.py#L122) and [current maintained source](https://github.com/pypa/setuptools/blob/main/setuptools/config/pyprojecttoml.py) agree on this default. A default is not proof that every repository asset is selected. | High, documentation plus actual code |
| Explicit runtime assets | The [official data-files guide](https://setuptools.pypa.io/en/latest/userguide/datafiles.html) distinguishes `package-data`, manifest-driven `include-package-data`, and exclusions. Explicit package-data patterns do not require a VCS plugin; use `/` in patterns on Windows. Runtime assets should live inside the package and be accessed using `importlib.resources`. | High for documented behavior |
| Actual data selection | Bundled `setuptools/command/build_py.py:120`–136 combines selected manifest files with package-data glob matches, then applies exclusions. Its implicit patterns include `.pyi` and `py.typed`. Compare the [tagged source](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/command/build_py.py#L120) and [maintained implementation](https://github.com/pypa/setuptools/blob/main/setuptools/command/build_py.py). Inspect both produced archives; source-tree presence alone is insufficient. | High for inspected code; artifact result still untested |
| Source distribution | The [official distribution guide](https://setuptools.pypa.io/en/latest/userguide/miscellaneous.html) documents `MANIFEST.in` for sdist inclusion/exclusion. Bundled [`sdist.py`](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/command/sdist.py#L112) adds `pyproject.toml` and selected Python/data sources; [`egg_info.py`](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/command/egg_info.py#L580) assembles the source manifest. Use intentional inclusion rules for skills, manifests, examples and evaluation assets; inspect exclusions for private inputs and generated state. | High for mechanism; project rules not yet reviewed |

The local source hashes below allow these inspections to be tied to the checked artifact, independently of a moving `main` link:

| Archive source member | SHA-256 |
|---|---|
| `setuptools/config/pyprojecttoml.py` | `60cbb93dd6c9248e5ace9ea447f6e833599f95fe67a8e03e227178b3a2e72e0c` |
| `setuptools/command/build_py.py` | `0c26e3bc1d7c9242fec542b9aef9739b40bab704de3b1361caf243c716bb7c82` |
| `setuptools/command/egg_info.py` | `596528cd1dc3642ad6b134211d73b280c88451cae32d6a61113d3e66ca1cb26e` |
| `setuptools/command/sdist.py` | `25a426dbe79b5c8da4bf2ac18c928ff3234b3dae5e31b31e8acf3c09704c6259` |

## Execution and offline limits

Archive validation only reads data. Later installation or backend use is code execution. The wheel includes `distutils-precedence.pth`, whose text imports `_distutils_hack` and calls `add_shim()` when its environment condition is enabled. That startup hook was read, never executed by this review. The bundled [`build_meta.py`](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/build_meta.py#L290) executes setup code during backend hooks. Its wheel/sdist requirement hooks start with an empty requirement list, then collect setup requirements; they do not establish that every possible project build needs no other packages. Bundled [`config/expand.py:154`](https://github.com/pypa/setuptools/blob/v79.0.1/setuptools/config/expand.py#L154) can evaluate a module when static dynamic-attribute reading fails. Static project metadata and no plugins/custom commands keep the proposed first trial easier to assess.

**Offline feasibility is supported, not yet functionally demonstrated:** the wheel contains the backend and vendored support modules, has no unconditional base Requires-Dist, and passes the described integrity checks. Any declared or backend-reported build requirements must be locally available, and the chosen frontend must be configured to use local inputs. This review made no statement that an arbitrary backend invocation is network-free. Keep the checked input in a disposable build environment; do not treat a `.whl` filename as a supported direct-import interface. The [wheel specification's direct-import discussion](https://packaging.python.org/en/latest/specifications/binary-distribution-format/#is-it-possible-to-import-python-code-directly-from-a-wheel-file) explains that distinction.

At the initial repository inspection, `pyproject.toml` and `MANIFEST.in` were absent. This review therefore does not approve any subsequently authored project configuration. Required follow-up evidence is a recorded sdist/wheel build with the actual backend version, complete archive inventory and RECORD checks, and an isolated wheel install plus CLI/resource smoke test from outside the checkout. Rebuilding a wheel from the sdist is useful evidence that required build inputs were included. No such result is implied by this report, and only the coordinator may mark I08 verified.

## Reproducing the decisive outer checks

Run the following with the same local `python.exe -I -B -` using a stdin script. It imports stdlib modules only and neither extracts nor imports the wheel:

```python
import base64
import csv
import hashlib
import io
import ntpath
import stat
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

path = Path(r"C:\Users\bagma\AppData\Local\Programs\Python\Python314\Lib\test\wheeldata\setuptools-79.0.1-py3-none-any.whl")
raw = path.read_bytes()
print(len(raw), hashlib.sha256(raw).hexdigest())
with zipfile.ZipFile(io.BytesIO(raw)) as archive:
    infos = archive.infolist()
    names = [entry.filename for entry in infos]
    assert not [name for name, n in Counter(names).items() if n > 1]
    assert len(set(name.casefold() for name in names)) == len(names)
    for entry in infos:
        name = entry.filename
        normalized = name.replace("\\", "/")
        assert not PurePosixPath(normalized).is_absolute()
        assert not ntpath.isabs(name) and not ntpath.splitdrive(name)[0]
        assert ".." not in PurePosixPath(normalized).parts
        assert not any(char in name for char in ("\\", ":", "\x00"))
        assert stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR)
        assert not entry.flag_bits & 1
    record = "setuptools-79.0.1.dist-info/RECORD"
    rows = list(csv.reader(io.StringIO(archive.read(record).decode(), newline="")))
    assert all(len(row) == 3 for row in rows)
    assert len(rows) == len(set(row[0] for row in rows))
    assert {row[0] for row in rows} == {entry.filename for entry in infos if not entry.is_dir()}
    for name, digest, size in rows:
        if name == record:
            assert digest == size == ""
            continue
        payload = archive.read(name)
        algorithm, expected = digest.split("=", 1)
        assert algorithm == "sha256"
        actual = base64.urlsafe_b64encode(hashlib.sha256(payload).digest()).rstrip(b"=").decode()
        assert actual == expected and len(payload) == int(size)
    assert archive.testzip() is None
    print(len(infos), len(rows), "outer integrity checks passed")
```

This snippet reproduces the decisive outer checks; the embedded-manifest inventory and source inspection above are additional recorded observations. Recheck the whole-file digest immediately before any later use because this review describes the bytes observed on the review date.

## Subsequent project packaging-code review

What this change does: the new project metadata selects setuptools 79.0.1 and packages `context_xray` from `src`. A builder command copies selected canonical public assets into package resources, records their hashes, and detects or removes obsolete copies. `MANIFEST.in` also selects public builder material for the source distribution.

Reviewed `pyproject.toml`, `MANIFEST.in`, `tools/package_assets.py`, and `tests/test_packaging.py`, plus resource callers in `src/context_xray/cli.py` and `src/context_xray/evaluation.py`. Expected use is a single developer/build job working on a trusted checkout, without concurrent modification of asset paths. This is not a hostile multi-user filesystem protocol.

**No reproducible must-fix defect found in the reviewed code snapshot.** This does not certify the unbuilt distribution. Review observations:

- The build-system requirement pins the exact checked backend; project name, version and entry point agree with the current module/CLI. `license = "MIT"` and `license-files = ["LICENSE"]` are supported by 79.0.1; current documentation dates this support to 77.0.0. Empty runtime dependencies are distinct from the optional development tools. `requires-python = ">=3.11"` is a declared support policy; this review did not run a Python-version matrix.
- Package discovery limits Python packages to `context_xray` and disables namespace discovery. Explicit package-data patterns select generated resources and `py.typed`; an additional pattern includes the hidden `.claude-plugin` JSON directory that ordinary globs could miss. Actual archive inventory must still establish inclusion.
- The synchronizer reads only `plugin`, `docs`, `benchmarks` and optional `registries`. Its suffix/dot-directory rules exclude `.env`, caches and unrelated binary/source extensions, with a deliberate `.claude-plugin` exception. It excludes the three named builder design documents from wheel resources. All inputs are read and checked before planned writes; actual resource files and generated manifest bytes are compared to canonical inputs. Changed, removed, corrupted and extra copies are detected; obsolete generated files are removed on synchronization.
- `_files` rejects source and destination symlinks/reparse points before reading their contents. The three destination ancestors are also checked, preventing an existing junction at `src`, the package directory, or the resource root from redirecting writes. The implementation does not provide atomic multi-file replacement or a platform-wide guarantee against concurrent link swaps; no such guarantee is needed or claimed for the assumed single builder job.
- The selection rules are a tree/extension allowlist, not content redaction. A non-hidden `.json` or `.txt` under an approved canonical tree is selected regardless of its name or contents. The sdist additionally selects all `research/*.md` and filename-selected redacted/experiment JSON. Public machine paths in research are included intentionally; filename patterns do not prove sanitization. Only public, reviewed material belongs in those trees, and final archive contents still need inspection.
- Resource synchronization is an explicit builder command. The standard backend does not call it automatically. The release process/CI must run synchronization plus `--check`, then build from that checked state, to support a claim that the distributed copies match canonical assets. At review time `.github` was absent, so this end-to-end gate was not reviewed.

Validation performed on the new code:

| Check | Result |
|---|---|
| `python -B -m unittest discover -s tests -p test_packaging.py -v`, with child bytecode writes disabled | 7 tests passed, 0 skips; includes changed source, stale copy removal, corrupted copy/manifest, private/compiled exclusion, missing required tree, source link rejection |
| Four independent temporary directory-junction probes targeting `src`, `src/context_xray`, `src/context_xray/resources`, and a nested resource directory | All returned exit 2; outside sentinel bytes and directory contents stayed unchanged |
| `python -B tools/package_assets.py --check` against the real checkout | Exit 1; generated resources/manifest were absent and expected files were listed. This is a genuine pending release check, not a passing asset-sync result. |

At this second inspection README.md and LICENSE were also absent; the I05 documentation work was still in progress. Their metadata references and the absent generated resources are recorded as known pending work, not silently treated as tested artifacts. The current code/tests cover builder behavior, while source-distribution creation, wheel creation, wheel-from-sdist reconstruction, installed CLI/resources, and archive privacy checks remain pending.

Reviewed snapshot hashes:

| File | SHA-256 |
|---|---|
| `pyproject.toml` | `aa37d114865101bf739d6cec29b2475a617768f623075c537bd2f5ddedb8be94` |
| `MANIFEST.in` | `e6d486376f6c6b8f290e10a6c24fb661e76a4f0b31c432e1cc414f82b51683a5` |
| `tools/package_assets.py` | `cc5869a6484bc8221db1e635172a80d0fc58c4cccfe36f3289eef74c79343fde` |
| `tests/test_packaging.py` | `9f514a995be2a8560853eb24ad286ad54138aa46208fbfa0481fee7268632038` |

Verdict: the reviewed code is suitable to proceed to the pending artifact checks. Do not mark release packaging verified until I05 outputs exist and the recorded checks pass.

Not checked: actual project artifacts, supported-runtime matrix, complete dependency vulnerability status, or content-level redaction of every selected public asset.

## Provisional artifact and installed-package delta review

Reviewed later on 2026-11-29. This section supersedes the earlier absence of artifacts/resources and records a provisional build while parallel source and documentation work continued. It does not certify the final distributable.

The only reviewed metadata delta is `include-package-data = true` to `false`; current `pyproject.toml` SHA-256 is `066ddba61179f71357e7ceefdbfd58e7fd130201d3e689dcbe9c785d44f4aace`. The packaged sdist configuration also contains `false`. Explicit `package-data` patterns remain. This is supported by the inspected 79.0.1 code: disabling manifest-driven discovery skips `analyze_manifest`, while `find_data_files` still expands explicit package-data patterns. The actual wheel inventory confirms those patterns included all generated resources; no namespace-package inference is required for them. The build author's namespace-warning rationale was supplied in the handoff, not independently reproduced by this reviewer.

| Provisional artifact | Independent checks |
|---|---|
| `dist/context_xray_audit-0.1.0b1-py3-none-any.whl` | 129,190 bytes; SHA-256 `3f35975fd2bd7b3a1488261589705f555ffe771049d098595bdf980175ba7094`; 64 unique file members; 63 SHA-256/size matches plus blank RECORD self row; no missing/extra RECORD paths, unsafe paths, case collisions, links, encryption or CRC errors |
| Wheel resources | 44 files: 43 hash-listed canonical assets plus `asset-manifest.json`; every manifest digest passes; all 44 byte-match generated `src/context_xray/resources` with no missing/extra generated resource files; includes hidden plugin JSON and `py.typed` outside the resource subtree |
| Wheel metadata | Name/version/console entry point agree; Metadata-Version 2.4, MIT License-Expression and included license file, Requires-Python `>=3.11`; only three optional `dev` requirements; WHEEL purelib `py3-none-any`, generated by setuptools 79.0.1 |
| `dist/context_xray_audit-0.1.0b1.tar.gz` | 340,366 bytes; SHA-256 `327d67d6ebf4883fea7c1637e69335a85a708ac1544ef8e4a2e0432fc3c527fe`; one root; 250 members comprising 186 regular files and 64 directories; no unsafe paths, duplicate/case-colliding names, symlinks, hardlinks or special entries |
| Sdist member allowlist | 178 regular paths selected by MANIFEST rules plus 8 expected backend-generated metadata files (root PKG-INFO/setup.cfg and six egg-info files). No unexpected selected path, or `.git`, build-tool, verification, virtualenv, cache, compiled, environment-file, database, log or JSONL state member was found. Canonical and generated asset copies are intentional. |

Tar/ZIP inventory used stdlib archive readers without extraction or executing archive code. An independent delegated paths-only sdist review agreed with the inventory. Sdist filename checks cannot establish content-level redaction; the 47 included research files and other selected public inputs still have the privacy boundary described above.

The existing isolated installation `.verification/packaging-venv` has `include-system-site-packages = false`. All installed Python module and resource bytes match the provisional wheel. An independent smoke rerun used a fresh temporary working directory outside the checkout, removed PYTHONPATH/PYTHONHOME, and disabled bytecode writes. `python -I` confirmed the import path was that venv's `site-packages`, version `0.1.0b1`, and bundled corpus availability. Its installed console `--help`, `detect`, default-resource `evaluate`, default-fixture `benchmark`, and `analyze` on a synthetic duplicate-paragraph project all returned zero with empty stderr. Evaluation/benchmark JSON had schema version 1; analysis created report/status JSON and workbook HTML. The temporary outputs were cleaned. These independently reproduce the successful behavior recorded in `.verification/packaging-smoke.json` for this installed snapshot.

### Snapshot drift and release follow-up

The provisional artifacts are already behind current canonical/source files:

- The wheel and generated resource copy of `benchmarks/fixtures/benchmark-result.json` differ from the current canonical file. All other resource paths existing in that wheel matched their canonical source at comparison time.
- Current source module bytes differ from the wheel for `capture.py`, `changes.py`, `cli.py`, `detect.py`, `evaluation.py`, `models.py`, `report.py`, and `semantic.py`. Installed modules match the wheel, so the passing installed smoke checks cover the older snapshot.
- The independent sdist comparison found eight newly selected source paths absent from the provisional archive: `benchmarks/README.md`, three `benchmarks/fixtures/quality-*.json` files, `docs/index.html`, `docs/style.css`, `research/reviews/I04.md`, and `research/tasks/I03.md`.
- The latest real `tools/package_assets.py --check` returned exit 1 for `asset-manifest.json`, `benchmarks/README.md`, the changed benchmark result, three quality fixtures, `docs/index.html`, and `docs/style.css`. This is an expected integration prerequisite during active work, not a passing final sync check.

**Should fix — include README-linked root guidance in the sdist.** `MANIFEST.in:1` selects README/LICENSE but omits `SECURITY.md` and `CONTRIBUTING.md`. Both now exist in the checkout and the packaged README links to them, but neither is present in the sdist. Add those two root filenames to the explicit include rule before the final rebuild; otherwise those links remain broken for source-distribution users.

Verdict: the provisional build demonstrates backend operation, explicit wheel resource inclusion, clean member selection, and installed CLI behavior on this Python 3.14/Windows environment. Freeze source/docs, address the root guidance omission, resynchronize, rebuild and reinstall, then repeat final archive/installed checks before marking distributables verified. The coordinator owns that integration step.

Not checked: final rebuilt artifacts, wheel reconstruction from the sdist, other supported Python/platform combinations, complete dependency vulnerability status, or content-level redaction of every selected public asset. No further production files were modified by this review.
