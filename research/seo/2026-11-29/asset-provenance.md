# SEO discovery and social asset provenance

Date: 2026-11-29. Scope: four new project-site assets. These assets do not change the application's behavior, existing visible HTML copy, or benchmark measurements. Their presence in source is not proof of deployment, indexing, traffic, or AI citations. Independent public-source approval and final built-site verification remain coordinator responsibilities.

## Files and decisions

| Source file | Content and boundary |
|---|---|
| `docs/sitemap.xml` | Fourteen unique HTTPS canonical URLs, matching `before/exact-url-inventory.json`. Directory URLs represent the home and environment index pages; other pages retain their `.html` URLs. No invented `lastmod`, `changefreq`, or `priority` values. |
| `docs/robots.txt` | Informational project-path copy with a sitemap declaration and prominent comments explaining that this location does not control crawler access. It is not an origin-policy deployment. |
| `docs/llms.txt` | Optional experimental documentation map: fourteen canonical HTML pages, repository, two registries, and benchmark source directory. Product and observation boundaries appear before the link lists. No indexing or citation guarantee. |
| `docs/assets/og-context-xray.png` | New deterministic 1200 × 630 RGB PNG, 41,605 bytes including embedded code-origin provenance. Existing product name, existing “See. Review. Improve what you control.” wording, local Python CLI/offline workbook description, and project URL. No new results or performance claims. |

The metadata implementation must copy exactly these four assets into the release tree. The public source-review inventory must include their exact bytes. The social-card source generator is research tooling and is not a runtime website asset.

## Hosting and standards

Google's robots specification requires the file at the origin's top-level `/robots.txt` and explicitly excludes subdirectory robots files. Therefore `https://sandeshbagmare.github.io/context-xray/robots.txt` does not govern crawling. Any future origin-wide policy requires a separate owner decision and delivery through the origin-root repository or a controlled custom domain. See [Google's robots.txt specification](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec), checked 2026-11-29.

The llms.txt proposal is different: its v2.1 text, modified 2026-11-28 and checked 2026-11-29, permits files under a subpath covering that subtree. It recommends a title, summary, explanatory text, and categorized link lists. This is a proposal and convenience map; no search-ranking or citation benefit is assumed. See [the llms.txt proposal](https://llmstxt.org/). No Markdown alternate links are claimed because this build does not publish Markdown copies of each page.

## Social-card generation

The card uses the existing site palette: paper `#f7f9fc`, ink `#14233d`, muted `#506079`, blue `#1746d1`, and rule `#cbd4e2`. It uses the unmodified official Onest variable TTF already obtained for the site, with source, full OFL text, and fingerprint recorded in `.verification/brand-font-provenance.json` and in the stylesheet. It introduces no remote resource request or new browser dependency.

Font source: `https://raw.githubusercontent.com/google/fonts/main/ofl/onest/Onest%5Bwght%5D.ttf`, retrieved 2026-11-29. SHA-256: `966c5c29b4755da84b6854d5c21dd4eaa2420225d0e9874de602de176d4a9f31`. Copyright: 2021 The Onest Project Authors. License: SIL Open Font License 1.1. The generator rejects a different font hash.

Generation environment: Python 3.14.8 and already installed Pillow 12.3.0. No dependency installation, AI image generation, or network fetch was used to render the card. The PNG contains rasterized text, not an embedded font. Reproduction from the repository root, after obtaining the same reviewed font:

```text
python research/seo/2026-11-29/generate_social_card.py .verification/brand-font/Onest-wght.ttf docs/assets/og-context-xray.png
```

Embed the exact truthful code-origin record using the project's verified Impeccable engine, then read and scan it:

```powershell
& '.verification/impeccable-skill/scripts/impeccable.cmd' embed-prompt 'docs/assets/og-context-xray.png' --prompt-file 'research/seo/2026-11-29/social-card-origin.txt'
& '.verification/impeccable-skill/scripts/impeccable.cmd' embed-prompt 'docs/assets/og-context-xray.png' --read
& '.verification/impeccable-skill/scripts/impeccable.cmd' embed-prompt --scan 'docs/assets'
```

The verified engine is version 0.1.32, SHA-256 `97f56fc57d14fee25af6f0656703a0471292ce2319a482c680c71afec06ce0cb`. Its pinned source is `pbakaus/impeccable` commit `89dd7ea1627fa5a68fc528212293fa9e46ee8972`, `crates/context/src/embed_prompt.rs`. This version has no standalone `--origin` option: it requires the generic `--prompt` or `--prompt-file` input and stores it under the `impeccable:prompt` PNG text key. The supplied record explicitly says it is code-rendered source provenance, not an AI image-generation prompt. It includes the generator fingerprint, renderer versions, font/license sources and hashes, and the source-copy/palette paths. No AI image-generation history is fabricated.

The generator asserts text bounds and reopens the saved file to verify the PNG format and dimensions. Two separate render-and-embed runs in this environment produced byte-identical final output, SHA-256 `35bf8dfb567c6a021ebb7c059451adcdab2dd5ad4a198cc0d3e3b79cde68d338`. The engine read back the complete origin record, and its scan reported `1 raster, 0 missing`. The pre-embedding raster was 40,684 bytes with SHA-256 `d4681ba672f7f11a08ade05a6ec933014c552b12a477004e6ec120de85c4b3ec`; provenance insertion preserved the decoded RGB pixels. Exact raster bytes may vary with a different Pillow/FreeType build; the published PNG itself is the reviewed asset.

Recommended social-image alternative text: “Context X-Ray Audit. See. Review. Improve what you control. Local Python CLI and offline review workbook.”

## Checks performed

The local asset check parsed sitemap XML and required the exact fourteen-URL inventory, uniqueness, HTTPS/project-prefix consistency, and omission of unsupported date/frequency/priority fields. It extracted the llms links and required all fourteen canonical pages with no repeated links. It parsed the project robots copy, checked the sitemap declaration, and confirmed its sample directives would not disallow the listed URLs if evaluated as rules; this parser exercise does not make the project-path copy operative. It reopened the PNG, checked RGB/1200 × 630/PNG, and compared independently generated bytes. Raw result: `.verification/seo/assets-verification.json`.

The actual PNG was visually inspected at native size: product text and footer are legible, the color palette matches source CSS, and no content is clipped. The independent GEO specialist read `docs/llms.txt` and found its product definition, scope, evidence boundaries, and absence of citation promises accurate; this review is not the public manifest approval. Final built-asset links, HTTP delivery, social-platform fetches, and origin-root policy remain outside this local source check.

The generator passes `python -m ruff check research/seo/2026-11-29/generate_social_card.py`. Focused builder tests and the final release-tree audit are handled by the metadata implementer and independent audit specialists.
