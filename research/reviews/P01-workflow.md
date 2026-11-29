# Publication actions and generated-site gate

Date: 2026-11-29. Reviewer: publication_actions_check, with independent action_contracts subreview. This is a read-only publication gate; only ignored verification outputs were written. No tracked source, Git configuration, credential, or remote state was changed. No full test suite was rerun. Authentication and publication remain with the coordinator.

## Verdict

No action-contract or generated-site blocker was found for the inspected snapshot. This is primary-source contract verification plus local build/archive evidence, **not** a successful GitHub Actions run, artifact upload, Pages deployment, or final public response. Repository Pages workflow setup, remote permissions, and cloud execution must still be observed by the coordinator.

Source commit observed: `8faf582e20d662f7d9d27eee8872830f0e9e1d8c`.

| Inspected file | SHA-256 |
|---|---|
| `.github/workflows/site.yml` | `a7afcd7f118b75310c5ac4425175925048b73a0b57a862ce53437fbeedadbfb9` |
| `.github/workflows/ci.yml` | `fa06b8954ba71435bf4e06089a26a640ea890d1e7140834886bca475f2710bfc` |
| `tools/check_docs.py` | `5d7ff23cb0c799d25002728d0a6291e95d12ba9cd0eb1b093de8aedcb77eeacd` |

## Exact action contracts: primary source verified

The action_contracts subreview fetched the following immutable primary GitHub `action.yml` contracts and downloaded/inspected their exact bundled executable entrypoints in memory on November 29, 2026. These were real source reads, not deductions from the pin strings or floating README examples. All four entrypoints use Node 20 directly, with no composite-action nested `uses:` dependency.

- Checkout `11bd71901bbe5b1630ceea73d27597364c9af683`: [contract](https://raw.githubusercontent.com/actions/checkout/11bd71901bbe5b1630ceea73d27597364c9af683/action.yml), [executable](https://raw.githubusercontent.com/actions/checkout/11bd71901bbe5b1630ceea73d27597364c9af683/dist/index.js). Main and post entrypoint are `dist/index.js`. The `persist-credentials` input exists; exact bundled code at lines 1364-1367 calls `authHelper.removeAuth()` when `!settings.persistCredentials`. Both local workflows set `persist-credentials: false`.
- Setup Python `a26af69be951a213d495a4c3e4e4022e16d87065`: [contract](https://raw.githubusercontent.com/actions/setup-python/a26af69be951a213d495a4c3e4e4022e16d87065/action.yml), [executable](https://raw.githubusercontent.com/actions/setup-python/a26af69be951a213d495a4c3e4e4022e16d87065/dist/setup/index.js). Supports `python-version`; main is `dist/setup/index.js` with a post-job cache saver. The bundle resolves version inputs from line 96977, checks runner cache, and otherwise resolves/downloads from the Python release manifest. Its executable is not limited to Python versions released when the action itself was cut. The subreview fetched [the primary versions manifest](https://raw.githubusercontent.com/actions/python-versions/main/versions-manifest.json), which contained stable 3.14.10 x64 builds for Windows and Linux 22.04/24.04/26.04. This is available-manifest evidence for the workflow's `3.14` request; actual hosted installation remains untested.
- Upload Artifact `ea165f8d65b6e75b540449e92b4886f43607fa02`: [contract](https://raw.githubusercontent.com/actions/upload-artifact/ea165f8d65b6e75b540449e92b4886f43607fa02/action.yml), [executable](https://raw.githubusercontent.com/actions/upload-artifact/ea165f8d65b6e75b540449e92b4886f43607fa02/dist/upload/index.js). Main is `dist/upload/index.js`. All supplied inputs exist: `name`, `path`, `compression-level`, `if-no-files-found`, and `retention-days`. The bundle passes them to its artifact client.
- Deploy Pages `d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e`: [contract](https://raw.githubusercontent.com/actions/deploy-pages/d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e/action.yml), [executable](https://raw.githubusercontent.com/actions/deploy-pages/d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e/dist/index.js). Main is `dist/index.js`; `artifact_name` defaults to `github-pages`; the URL output is `page_url`. The source and bundle use `DefaultArtifactClient`, select the uniquely named artifact in the current workflow run, and pass its artifact ID to the Pages deployment API.

### `artifact.tar` compatibility

The official [upload-pages-artifact v3 tag API](https://api.github.com/repos/actions/upload-pages-artifact/git/ref/tags/v3) resolved during this review to `56afc609e74202658d3ffba0e8f6dda462b719fa`. Its [immutable contract](https://raw.githubusercontent.com/actions/upload-pages-artifact/56afc609e74202658d3ffba0e8f6dda462b719fa/action.yml) creates `$RUNNER_TEMP/artifact.tar` containing the site at tar root and then uploads that single file with `actions/upload-artifact@v4` named `github-pages`. This is the same artifact shape used locally, without importing that composite action's floating nested dependency.

The pinned upload bundle's single-file logic chooses the source file's parent as artifact root, so the artifact contains `artifact.tar` rather than an absolute runner path. At lines 3768-3774 it creates the ZIP transport wrapper; `compression-level: 0` controls wrapper compression, not the TAR payload. The pinned deploy bundle's missing-artifact error at lines 148679-148685 explicitly requires `actions/upload-artifact@v4 or later`. Together these primary sources support the local `tar` -> `upload-artifact` -> `deploy-pages` contract.

The official uploader additionally dereferences symbolic/hard links and excludes `.git`/`.github`; the local tar command does not. This difference is not a blocker for the inspected allowlisted generated tree: the local tree/archive contained only ordinary generated files and ordinary directories, no link members, no `.git`, and no `.github`. The workflow archives only `_site`, not the repository root. The conclusion does not extend to arbitrary replacement content in `_site`.

The deployment job has `needs: build`, `pages: write`, `id-token: write`, the `github-pages` environment, and `steps.deployment.outputs.page_url`. `publish` is a boolean manual-dispatch input defaulting to false, and the deploy condition uses `inputs.publish`. The workflow does not run configure-pages, so repository Pages setup is an external prerequisite. [Primary GitHub workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) was checked by the action subreview. No remote setup or authorization is inferred from this source review.

## Fresh local renderer, project-path and archive evidence

Command: `python tools/check_docs.py --build-site .verification/publication-actions-site-af5899a9`.

Exit: **0**. Output: structure, local links, registry references and reviewed-content hashes pass. The gate explicitly distinguishes reviewed hashes from external truth/freshness and host compatibility. No external claims were re-certified by the offline build.

Emitted tree: **17 files, 14 HTML pages, 151,493 bytes**:

```text
analyzers.html
capabilities.json
environments/claude-code.html
environments/codex.html
environments/copilot.html
environments/cursor.html
environments/generic.html
environments/index.html
environments/opencode.html
evidence.json
index.html
installation.html
limitations.html
reference.html
style.css
techniques.html
updating.html
```

An independent HTMLParser/urllib URL resolution check used `https://example.github.io/context-xray/` as the base. **187 local links/assets/fragments** resolved inside that project path and to existing files/anchors; **0 errors**. There were 213 external references; their availability/truth was outside this check. No root-absolute path escaped the project prefix. CSS had no `url(...)` or `@import` dependency. No script/iframe/object/embed/form elements were emitted.

The renderer uses its script-relative repository root for sources; the output resolves from the command working directory. GitHub's default workflow working directory therefore matches the shown `_site` path. The fixed page list plus `docs/environments/*.md` and four named public files are emitted. The one-level nested environment pages use `../` for stylesheet/home/registry links. It does not recursively copy docs, research, arbitrary assets, or the repository.

Direct `build_site` probes rejected `.`; `docs`; nonexistent descendants of `docs`, `plugin`, and `src`; and the existing nonempty generated destination. No rejected child directory was created. All 17 existing output file hashes were unchanged after the refusal. Existing tests for raw-markup escaping, private builder-page exclusion and nonempty-output preservation were read; the full test suite was deliberately not rerun.

Local tar command: `tar --directory <generated-directory> -cf .verification/publication-actions-artifact.tar .`.

Exit: **0**. The local Windows tar produced **167,424 bytes**, SHA-256 `9bc5dfe8323c00679f0ff5e82f5e9cc3b7a2048f24f5547ba555010dfe5a600f`. Python tarfile inspection found exactly the 17 generated files at tar root (plus `.` and `./environments` directories), **0** symbolic/hard links, **0** absolute/traversal names, and no extra files. This is local format evidence; Ubuntu runner execution and GitHub extraction were not executed here.

## Publication boundary and privacy checks

The emitted Pages tree has no raw research directory, source session capture, builder ledger, original request, credential file, executable script, or symlink. Basic scans found no GitHub token, private key, authorization-header secret, personal-home path, or long conversation/session identifier pattern in the emitted files. This is a bounded scan and allowlist inspection, not a universal guarantee against every possible sensitive string.

A separate path-only scan of **227 tracked files** found no GitHub/provider credential pattern, authorization-header secret pattern, or private-key pattern. `.verification/`, `.build-tools/`, `.env` variants and `dist/` had no tracked paths. `git check-ignore` confirmed the ignored verification outputs and original-request file.

The tracked source repository intentionally includes research/review artifacts and **redacted** request fixtures. In all inspected request fixture copies, non-synthetic captured input text is a redaction marker; the only retained input text is the explicit XRAY synthetic capture sentinel. The experiment fixtures use `xray-synthetic`, declare `real_model_used: false`, redact other captured text and tool descriptions, and omit or mask session/cache/installation UUID metadata. These files are not emitted to Pages.

**Source-repository metadata advisory:** local workstation/home paths remain in six historical builder reports: `DECISIONS.md`, `research/findings/R06.md`, `research/findings/R09.md`, `research/reviews/I08-backend.md`, `research/reviews/V02-publication.md`, and `research/team-trial.md`. This is path metadata, not an exposed credential or raw session body; the coordinator was notified before publication. A public source repository will expose this metadata if those historical reports are preserved. The clean Pages-tree result does not mean every source report is free of all local metadata.

## Limits and handoff

Not checked here: complete security audit, exhaustive semantic privacy review of every tracked prose line, real cloud artifact upload/extraction, hosted Python installation, repository Pages/environment configuration, successful deployment, or final unauthenticated public HTTP response. No authentication details were read or printed. Git's ownership check was handled only with `git -c safe.directory=<project>` on individual read-only commands; no permanent Git safe-directory setting was added.

The coordinator should use the existing authorized publication sequence and record actual remote commit, Actions conclusions, Pages URL and public asset response. This gate adds no user-approval requirement and does not re-open the completed local test/packaging gates.


## Final public deployment closure ? 2026-11-29

Independent reviewer: publication_actions_check, with action_contracts reviewing the cleanup diff. Fresh checks completed at **2026-11-29 09:06:02 UTC**, with the artifact metadata binding rechecked immediately before this append. The earlier preflight above remains dated history. Its cloud execution/public-delivery limitations are now closed for the exact deployed revision below; its product-scope and privacy qualifications are unchanged.

**Result: public repository, CI and Pages deployment independently verified. No publication blocker remains in this review's scope.**

### Actual public workflow results

Unauthenticated HTTPS GETs to the primary GitHub REST API, using only public Accept/User-Agent/API-version headers, returned:

- [Repository](https://github.com/sandeshbagmare/context-xray): `private: false`, `visibility: public`. [Public repository API](https://api.github.com/repos/sandeshbagmare/context-xray).
- [Remote main](https://api.github.com/repos/sandeshbagmare/context-xray/branches/main): `826c81fbce6e521cd4d36d7b21de1e1b04a39a1a`.
- [CI run 46245382389](https://github.com/sandeshbagmare/context-xray/actions/runs/46245382389): `completed`, `success`, event `push`, exact same head. Started `2026-11-29T09:01:56Z`; updated `2026-11-29T09:03:03Z`. The [public jobs API](https://api.github.com/repos/sandeshbagmare/context-xray/actions/runs/46245382389/jobs) confirms both `verify (windows-latest, 3.14)` and `verify (ubuntu-latest, 3.11)` succeeded. In each job, dependency installation, asset synchronization, Test, Type check, Lint, docs build, and wheel/sdist build steps all concluded `success`.
- [Pages run 46245384551](https://github.com/sandeshbagmare/context-xray/actions/runs/46245384551): `completed`, `success`, event `workflow_dispatch`, exact same head. Started `2026-11-29T09:01:58Z`; updated `2026-11-29T09:02:29Z`. Its [public jobs API](https://api.github.com/repos/sandeshbagmare/context-xray/actions/runs/46245384551/jobs) confirms successful build and deploy jobs, including the pinned action upload and deployment steps.

The web-retrieval tool could not access the new public URLs during this follow-up. The successful evidence above and below comes from direct public HTTPS requests to the primary GitHub and Pages hosts, not from cached search output or the coordinator's status claim. No credential store, token, authenticated browser, private API or authorization header was read or used by this reviewer.

### Exact deployed artifact and public bytes

The coordinator downloaded the deployment artifact to ignored local proof files. This reviewer independently inspected that ZIP/TAR in memory without extraction, checked its digests, and fetched the live public files again. Artifact origin was independently bound through [public artifact metadata 15303324472](https://api.github.com/repos/sandeshbagmare/context-xray/actions/artifacts/15303324472): name `github-pages`, workflow run `46245384551`, head `826c81fbce6e521cd4d36d7b21de1e1b04a39a1a`, API digest matching the downloaded ZIP SHA-256.

- Transport ZIP SHA-256: `b5a655894a3ede1a6099eb9406847f5e981dd04064c81982f5d8ef1cad8051c3`.
- ZIP contained exactly `artifact.tar`; TAR SHA-256: `3955993539b008011bb1c6e6bf2ce3b737905a3734022bb46b1d298ae9a8e404`.
- TAR contained exactly the same **17 allowlisted regular public files** listed in the preflight, plus ordinary directories. No symbolic/hard links, special files, absolute/traversal paths, duplicate member names, research directory or extra files were present.
- Fresh unauthenticated GET of [the canonical public root](https://sandeshbagmare.github.io/context-xray/) returned **200** at the expected URL. Its raw bytes equal deployed `index.html`, including the expected Context X-Ray Audit title and coverage/evidence sections.
- Fresh unauthenticated GETs of **all 17 named files** returned **200** without origin/project-path changes. Every response's raw bytes and SHA-256 exactly match the corresponding deployed TAR member and the coordinator's recorded per-file proof. This is an actual cloud-byte comparison, stronger than a local build prediction.
- Parsing the deployed HTML and resolving its relative URLs at the actual public project base found **187 local asset/link/fragment references**, all within `/context-xray/`, all targeting the served file set and existing anchors.
- All 17 cloud files also match the earlier local Windows renderer after CRLF-to-LF normalization. That comparison explains the platform newline difference only; **no normalization was used for the deployed-artifact-versus-live-response proof**.

Local supporting proof, intentionally ignored from source publication: `.verification/publication-deployed-artifact-exact.json` and `.verification/publication-deployed-artifact.zip`. The JSON includes every public response/artifact hash and the coordinator's `2026-11-29T09:04:15.896833+00:00` capture; this review independently repeated the public checks afterward.

### Four test-cleanup changes independently reviewed

The range `8faf582e20d662f7d9d27eee8872830f0e9e1d8c..826c81fbce6e521cd4d36d7b21de1e1b04a39a1a` contains four cleanup edits across three tests:

- `tests/test_capture.py`: `InventoryTests.test_inventory_skips_junction_and_rejects_linked_root_ancestor`.
- `tests/test_capture_adversarial.py`: `InventoryBoundaryTests.test_junction_ancestor_cannot_redirect_inventory_or_capture_reads`.
- `tests/test_detect.py`: `DetectTests.test_linked_markers_are_not_followed` and `DetectTests.test_linked_root_is_rejected`.

The independent action_contracts subreview inspected the complete diff and parsed assertion/skip calls at both commits. Each behavioral change is confined to `finally`: use `unlink()` for an actual symbolic link, otherwise use `rmdir()` for the directory junction. **All 11 assertion/skip calls are identical**; setup, skip conditions and tested behavior remain unchanged. The complete range changes only those three test files and five report/status/review documents; nothing under production `src/`, `tools/` or `.github/` changed. No blocker was found. No local suite was rerun for this closure; the fresh hosted CI results above are separate observed execution evidence.

### Freeze handoff

This reviewer changed only `research/reviews/P01-workflow.md`, by appending this dated closure. The entire prior preflight was preserved byte-for-byte. No credentials, Git global trust setting, remote state, production source, product docs/registries or other tracked files were changed here. Only the coordinator should stage/commit builder closure documents and perform the final immutable packaging rerun. Public deployment closure does not claim P5.1 real-host reconstruction, P5.3 actual provider cost/quality, or other still-disclosed original-scope gaps are complete.
