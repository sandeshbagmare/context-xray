# Keeping the evidence and docs current

The shared [evidence registry](evidence.json) and [capability registry](capabilities.json) are the source of claim IDs used by the site and portable skills. Relevant evidence IDs: `E-PRIOR-ART`, `E-PACKAGING`, `E-SKILLS`, `E-BOUNDARY`. Relevant capabilities: `C-CATALOGUE`, `C-SITE`, `C-HOST-NATIVE`. The initial source survey was retrieved **2026-11-29**. A date records when a claim was inspected; it does not make the claim permanently current.

Run the offline consistency and reviewed-content check from the source checkout:

```text
python tools/check_docs.py
```

The source-checkout module equivalent is:

```text
python -m context_xray check-docs
```

For module use directly from a checkout, first use the [installation guide](installation.md) to set `PYTHONPATH=src`. A standalone installed wheel needs the source checkout for this builder check. The checker verifies registry structure and referenced IDs, required evidence source/date/confidence, skill/site synchronization, supported local documentation links, and exact public-file hashes bound to a separately authored source-review record. The gate detects unreviewed content drift; independent source review establishes truth. It does **not** open external URLs, establish freshness or host compatibility, or decide whether prose is true. A passing check means the current content matches the recorded review, not that the automation proved its claims.

## Review every public text change

The source checkout's `docs/reviewed-content.json` binds exact SHA-256 file bytes to nonempty evidence IDs. Its scope is the README, public docs and portable plugin assets. Builder-only architecture, exploration and plan pages are excluded. New files, removed files, edits and appended claims fail until their manifest entries and independent review are updated. The manifest is excluded from its own file list; a separate record at `research/reviews/V03-docs-content.json` binds its digest, avoiding a circular self-hash.

After authoring and checking sources, update the relevant file hashes and evidence IDs with your author identity. A different reviewer must examine the exact content and evidence, record their identity, retrieval/review date, acceptance and source-review notes, and bind that record to the final manifest digest. The gate requires a different reviewer name and current digest. It cannot authenticate identities or prevent a person from fabricating a review record; repository review controls and actual independent source inspection supply that trust. Never refresh hashes merely to clear a failure without reviewing the changed claims.

## Refresh a claim

1. Open the exact primary source and record the retrieval date, version/revision and the narrow behavior it supports. Prefer a pinned commit for implementation claims. Keep a moving-branch link explicitly dated when a pinned reference is unavailable.
2. Seek a different kind of evidence or a reproducible experiment for consequential behavior. Documentation plus code from one upstream is useful corroboration, but not independent replication. Treat an issue as a report unless reproduced; distinguish an issue proposal from shipped behavior.
3. Update the existing registry entry when its claim scope is unchanged. If its meaning changes, introduce a new ID and update each skill/site reference deliberately. Keep uncertainty and prior compatibility limits visible.
4. Update product coverage only when its implementation/runtime evidence supports the new status. A documented integration is not an exercised integration. A synthetic test is not production accuracy, and a local count is not provider billing.
5. Run affected product tests and link/registry checks, then have a reviewer who did not author the change examine every changed claim and source. Update the reviewed-content manifest and separately authored review record, then run the full documentation gate. Record unsupported or conflicting observations rather than silently selecting the more favorable source.

Confidence is qualitative evidence strength. Keep source-level confidence separate from runtime verification and from a model's numerical score. Mark an untested prediction as an inference. Omit claims whose source or reproduced observation cannot support their wording.

## Refresh a host guide or skill

Check the current host's official discovery/extension contract before changing installation instructions. [Agent Skills](https://agentskills.io/specification) specifies the portable file format, but does not establish every host's native registration or support. Retrieved 2026-11-29; high confidence for specification scope. Confirm the exact installed host version and repeat an authorized capture test before declaring it exercised.

Keep the seven phase skills focused on end-user capture, analysis, contradiction review, routing review, optimization, reporting and regression. Builder task queues, research delegation, release gates and development hooks belong in the source repository and must not become user instructions in the plugin. Review each description because installed metadata can enter a host's selection catalog. Do not automatically copy skills or install third-party candidates while refreshing a catalogue.

For comparison-tool entries, inspect the exact version's license and subdirectory terms, privacy/exporter defaults, model calls, dependency loading and maintenance evidence before recommending reuse. Repository visibility, stars, a successful lint check or a permissive SDK root license does not establish the status of every hosted component or dataset.

## Static-site changes and publication

Use project-relative links and local assets. Keep required reading available in the docs directory; do not rely on an unpublished repository URL or a remote script/font. Confirm navigation and local links before building a Pages artifact. The generated audit workbook is a separate offline artifact; its small browser script supports selections while the application logic stays in Python.

[GitHub Pages custom-workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) describes publication permissions and deployment jobs. Retrieved 2026-11-29; high confidence for that documented contract, unverified for this repository's deployment. Workflow configuration or a locally rendered page is not proof of a public site. Publication remains unverified until the authorized remote repository, successful action and public URL are actually observed. The docs check makes no network or deployment claim.

See [limitations](limitations.md), [the source catalogue](reference.md), and [the site](index.html).
