# Reproducing the offline site audit

Run these commands from the repository root with Python 3.11 or newer. The audit scripts use only the Python standard library and read local files; they do not fetch URLs or query search, analytics, or performance services.

The frozen pre-metadata build is `.verification/brand-site-20261129`. To build the current site after the reviewed-content gate passes, choose a new empty output directory:

```powershell
python tools/check_docs.py --build-site .verification/seo/reproduced-after
```

The docs checker validates public-file review hashes, the independently authored review record, local links, registries, metadata and the exact sitemap URL set before rendering. It refuses to overwrite a nonempty destination. Once the build succeeds, run the before and after observations:

```powershell
python research/seo/2026-11-29/check_site.py .verification/brand-site-20261129 --mode before > .verification/seo/repro-before-check.json
python research/seo/2026-11-29/check_site.py .verification/seo/reproduced-after --mode after --before .verification/brand-site-20261129 --allow-installation-checkout-addition > .verification/seo/repro-after-check.json
```

The second command permits the reviewed source-checkout instructions added to the installation page, removes that exact addition for the body-text comparison, and compares all 14 visible page bodies. The checker independently validates title and description coverage, canonical URLs, JSON-LD, sitemap and discovery maps, local references, headings, script-free HTML, generated-table keyboard regions and the social PNG header/dimensions. Its JSON output includes raw counts, errors and caveats.

Run the regression tests with:

```powershell
python -m pytest tests/test_docs.py research/seo/2026-11-29/test_check_site.py -q
python -m ruff check tools/check_docs.py tests/test_docs.py research/seo/2026-11-29/check_site.py research/seo/2026-11-29/test_check_site.py
```

The `robots.txt` copied inside the project path is informational; only `/robots.txt` at the origin can set crawler policy. These offline checks do not measure indexing, traffic, field Core Web Vitals, or AI citations. A local browser performance experiment, if present in `after/findings/performance.md`, is a controlled diagnostic and is not a field result.
