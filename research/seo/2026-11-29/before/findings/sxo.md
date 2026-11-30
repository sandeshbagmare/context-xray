# Search experience baseline

Date: 2026-11-29. Specialist: `seo_sxo`. Status: complete offline baseline; relevant Google SERP evidence unavailable.

## Scope and method

The target is an open-source developer CLI, offline workbook, and documentation site. It is not a paid SaaS service, a local business, an e-commerce store, or an in-browser context analyzer. This assessment uses the immutable redesigned, pre-SEO build at `.verification/brand-site-20261129/`, not the older deployed site. All 14 HTML files were parsed for titles, headings, body text, and anchor destinations. The extracted inventory is `.verification/seo/sxo-before-page-inventory.json`.

Read instructions: repository `AGENTS.md` and `PRODUCT.md`; pinned `AgriciDaniel/claude-seo` commit `5d7d85ef32ade08dd4265cb678af8357ca6e6098`, `skills/seo-sxo/SKILL.md`, `agents/seo-sxo.md`, and the page-type-taxonomy, user-story-framework, and persona-scoring references.

The supplied taxonomy is commerce-oriented and has no dedicated documentation type. Its closest homepage classification is **Hybrid**, because the page combines a software explanation, workflow, evidence, and a local-installation CTA. The 13 generated pages are developer documentation, with education and onward navigation. This classification does not establish a Google SERP match. It does not justify adding prices, testimonials, a login, a hosted tool, or commercial schema.

The skill's external SERP step was attempted for `"Context X-Ray Audit"` and `AI context audit CLI instruction files`. The first search call returned HTTP 429 `gateway_concurrency_limit`. A later retry of the exact branded query returned three unrelated results: a podcast listing, a medical X-ray review, and a paper aggregator. They were excluded from intent analysis rather than treated as competitors or evidence of non-indexation. This generic search output is not a captured Google top ten. Organic positions, Google page-type consensus, PAA, ads, AI Overview, query volume, and searcher distribution remain unobserved. The branded homepage title and H1 do not provide a meaningful exact shared keyword. A descriptive working topic is **local AI context audit CLI**; it is a hypothesis from the product text, not a measured target query.

**SXO Gap Score: unmeasured.** The skill's 100-point SERP-alignment and persona scores would require evidence unavailable here. No substitute numeric score is presented as an SXO score. There is no evidence of a critical page-type mismatch or a ranking problem.

## Observed journeys and user stories

These are product-evidence stories, not SERP-derived personas or statements about actual visitor behavior. No emotional state, search volume, or conversion propensity is inferred.

| Story and stage | Observable source | Existing route and answer | Remaining limitation |
|---|---|---|---|
| As a developer evaluating the tool, I want to know what it inspects before I choose whether to install it. Awareness. | `PRODUCT.md` purpose; homepage hero and workflow. | Homepage says it inspects explicitly supplied request exports and candidate instruction files; workflow leads to `analyzers.html`, `environments/index.html`, and `techniques.html`. | Actual comprehension and time to answer were not user-tested. |
| As a developer ready to try the CLI, I want an installation and first-analysis path. Decision. | Homepage `Run your first audit` link; `installation.html` H1 `Install and run locally`. | CTA points directly to installation. The page gives Python 3.11+, explicit local install/module commands, inventory/import examples, and local workbook review. | A source checkout is assumed; the installation page has no direct repository/download acquisition link or clone step. |
| As a developer using a particular agent host, I want to distinguish shipped imports from researched native mechanisms. Consideration. | Homepage host links; environment index and six guides. | Five named host links and the environment index are directly reachable from home. Guides separate inventory, explicit request import, optional phase skills, and runtime evidence. | No broad native compatibility or complete model-context capture is established; the text states those limits. |
| As a skeptical evaluator, I want the denominator and limitations behind a savings example. Consideration. | Homepage benchmark sections and source links; `limitations.html`. | Synthetic fixture results, five pinned public repositories, four completed no-op inventories, CrewAI coverage limit, byte-derived units, and unknown provider costs/quality are disclosed. Links lead to the underlying benchmark artifacts and registries. | No production semantic accuracy, real provider savings, or downstream task quality measurement exists; none is inferred. |

Four of four selected tasks have a direct labeled homepage destination. This is a navigation-presence count, not a conversion, usability, or search-alignment score. The installation task has the acquisition gap described below. Structural checks from the technical/sitemap specialists independently cover link validity and site reachability; this report does not infer user success from a link's presence.

## Findings and priority actions

### Medium — Improve metadata that describes a filename rather than a task

Observed titles include `Index · Context X-Ray Audit` for the environment chooser, `Generic · Context X-Ray Audit` for explicit request import, `Reference · Context X-Ray Audit` for the source catalogue, and `Opencode · Context X-Ray Audit` instead of the documented `OpenCode` casing. The underlying H1s and content already explain the task. These titles are not duplicated and do not prove an indexing or ranking failure.

Action: retain the visible content and use accurate, page-specific titles/descriptions based on each page's existing H1 and first paragraphs. Suitable topics are environment/capture guides, explicit JSON request import, source catalogue, and OpenCode capture boundaries. Do not imply a live native adapter or provider-final observation. The metadata implementation belongs to the shared head/build work, not a separate body rewrite.

Dependency: approved metadata source and template generation. Failure check: reparse all 14 built pages; each title/description must be unique, nonempty, accurately scoped, and match its destination. Leading indicator after publication: inspect the rendered page title and Search Console query/page reports when the owner has access; search engines may choose different display text.

### Medium — Make source acquisition explicit before a first local install

The homepage promises `Run your first audit` and correctly targets installation. The guide accurately says `From a source checkout, install into your chosen environment explicitly:` before `python -m pip install .`, but none of its 17 anchor links is a direct repository root or download route. A visitor without the checkout must obtain that prerequisite elsewhere. The guide correctly states that no PyPI publication is implied; keep that qualification.

Action: an owner-reviewed future documentation addition can link to the actual public source repository and identify the needed checkout before the existing local install command. This is an editorial opportunity outside this head-only implementation scope; no body content or installation behavior was changed by this specialist.

Dependency: owner approval for visible documentation content. Failure check: a developer starting without a checkout should be able to locate the exact project source and reach `python -m context_xray --help` using the documented path, without guessing a package index or installing a similarly named project. Leading indicator: a small manual first-run test with a clean, explicitly chosen environment. No telemetry is required.

### Existing design/accessibility findings — keep attribution separate

The frozen redesign has known inline-SVG sizing and feature-layout defects owned by the design team. The structural browser review also identified six generated Markdown table scrollports outside the keyboard tab order. These can obstruct reading and evidence inspection; their corrections belong to the already assigned design/renderer work. They predate SEO changes and must not be described as SEO-caused defects or ranking gains. Recheck the final rendered build, including keyboard access and mobile layout.

## What is already useful

- Homepage copy states the local Python execution boundary and no default live hooks near the primary action.
- Installation separates the CLI from optional manual phase-skill copying and preserves supporting-reference requirements.
- Host guides state version-sensitive limits instead of treating file presence or a hook event as proof of complete context capture.
- Benchmarks retain unchanged outcomes, a failed coverage case, denominators, and unknown provider usage/cost/quality.
- The source catalogue explicitly distinguishes researched leads from execution tests or endorsements.

These are observations of supplied content, not evidence of ranking, authority, conversion, or AI citation performance. Adding unsupported marketing claims, testimonial badges, pricing, or word-count padding would weaken the factual boundary and is not recommended.

## Unmeasured and external follow-up

- Google SERP composition, query demand, live ranking, user intent distribution, and AI Overview presence remain unknown. One search attempt was rate limited, and the exact-query retry supplied only three unrelated results rather than a usable Google SERP sample.
- No authenticated Search Console, analytics, or user-research data was supplied to this specialist. No traffic loss, engagement rate, abandonment, conversion uplift, or searcher persona weight is asserted.
- The older deployed site can supply separately labeled HTTP/tool evidence; it cannot substitute for this frozen redesigned build's content or layout baseline.
- A future owner-run query study should record exact query, location/language/device/date, observed result URLs/types, and actual SERP features before assigning a formal SXO Gap Score or deciding that a different page type is needed.
- After publication, a modest task test can check first-run setup, host-boundary comprehension, and finding the benchmark denominator. Preserve zero/negative results and unknowns in that test too.

No application source, visible page copy, CSS, publishing state, or analytics configuration was changed by this audit.
