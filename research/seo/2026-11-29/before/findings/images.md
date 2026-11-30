# Image baseline - 2026-11-29

Scope and provenance: fresh offline census of all 14 static pages in `.verification/brand-site-20261129`, saved in `.verification/seo/visual/before-census.json`; reviewed against the pinned claude-seo `seo-images` skill and `seo-visual` agent at commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`. Site type is open-source developer software/documentation.

| Metric | Observed count | Interpretation |
|---|---:|---|
| `<img>` elements | 0 | No content-image alt-text or dimension denominator |
| `<picture>` elements | 0 | Not needed for absent raster content images |
| CSS background-image URL declarations | 0 | No hidden CSS image payload found |
| Inline SVG elements | 16 | 13 documentation wordmark icons, 3 homepage directional/check icons |
| SVGs decorative via aria-hidden on self/ancestor | 16/16 | Textual brand, direction and outcome information is also present in HTML |
| Missing content-image alt attributes | 0 | Not a claim of 100% raster-image SEO; no such images are present |
| Oversized raster images | 0 | No raster-image byte saving to claim |
| Raster images missing dimensions | 0 | Not applicable |
| Below-fold raster images lacking lazy loading | 0 | Not applicable |
| Shipping raster asset files in the preserved 17-file build | 0 | No image conversion is needed |

No new alt text is warranted for the existing decorative icons. Adding descriptive labels to them would repeat adjacent native text. The homepage comparison is HTML text inside a labeled figure, with an explicit synthetic benchmark qualifier and figcaption; its values are not trapped in an image. The generated documentation wordmarks have visible product-name text beside the hidden icon.

The unbounded homepage check/arrow icons are a CSS layout defect, reported in `visual.md` (V-01), not an alternative-text defect. Keep their hidden decorative semantics when bounding their dimensions.

## Minimal recommendation

Do not convert or add raster content images merely to satisfy an image checklist. The planned separate social-preview asset can be verified after it exists: inspect actual bytes/dimensions and absolute project URL, bind its attribution/provenance, and give its social metadata a concise equivalent description. Social metadata is not an in-body `<img>` and must not be counted as a new missing-alt defect. No search-result visibility or image traffic improvement is established by adding that asset.

No image SERP or image-search ranking data was available; no paid image service, external tracker, ImageGen call or image optimization dependency was installed for this audit. Final image checks remain pending the actual final build.
