---
name: Context X-Ray Audit
description: A clear research-sheet system for inspecting bounded context evidence.
colors:
  paper: "#f7f9fc"
  white: "#fff"
  ink: "#14233d"
  muted: "#506079"
  line: "#cbd4e2"
  blue: "#1746d1"
  blue-deep: "#1238a8"
  blue-pale: "#eaf0ff"
  focus: "#a83f00"
typography:
  display:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "clamp(2.8rem, 5.65vw, 5rem)"
    fontWeight: 600
    lineHeight: 1.06
    letterSpacing: "-0.04em"
  headline:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "clamp(2rem, 3.25vw, 3rem)"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.035em"
  title:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "22px"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  body:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.65
  label:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "12px"
    fontWeight: 500
    lineHeight: 1.6
    letterSpacing: "0.025em"
  code:
    fontFamily: 'Consolas, "Liberation Mono", monospace'
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.8
  reading-display:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "clamp(2.3rem, 4.5vw, 3.6rem)"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.035em"
  reading-body:
    fontFamily: '"Onest", "Segoe UI", Arial, sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.85
rounded:
  rule: "2px"
  label: "3px"
  control: "4px"
spacing:
  "8": "8px"
  "12": "12px"
  "16": "16px"
  "20": "20px"
  "24": "24px"
  "28": "28px"
  "32": "32px"
  "40": "40px"
  "48": "48px"
  "64": "64px"
  "76": "76px"
components:
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.white}"
    rounded: "{rounded.control}"
    padding: "12px 19px"
  button-primary-hover:
    backgroundColor: "{colors.blue-deep}"
    textColor: "{colors.white}"
  button-compact:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.white}"
    rounded: "{rounded.control}"
    padding: "8px 14px"
  navigation:
    textColor: "{colors.ink}"
  source-sheet:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "clamp(20px, 2.25vw, 30px)"
  boundary-callout:
    backgroundColor: "{colors.blue-pale}"
    rounded: "{rounded.control}"
    padding: "28px"
  disclosure:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.label}"
    padding: "22px 24px"
  resource-link:
    textColor: "{colors.blue}"
    padding: "28px 24px"
  resource-link-hover:
    backgroundColor: "{colors.blue-pale}"
---

# Design System: Context X-Ray Audit

## Overview

**Creative North Star: "The Technical Research Poster"**

The Technical Research Poster makes bounded evidence the visual anchor. Cool paper, deep ink, a committed cobalt field, precise rules and captioned source excerpts give Context X-Ray Audit a clear, inspectable character. The visual hierarchy makes a finding and its qualification readable together.

Open humanist sans typography carries the product and long reading; monospace identifies source text and command syntax. Flat ruled sections, restrained corners and quiet state changes keep the interface direct. A comparison is evidence with a caption, and a disclosure is a real reading control.

**Key Characteristics:**

- Cool paper and deep ink, with cobalt reserved for the demonstration, actions, links and structural emphasis.
- Onest for display and reading; system monospace for source excerpts and code.
- Ruled, open sections with small corner radii and an explicit evidence hierarchy.
- Native disclosures and local table scrollports retain detailed evidence on narrow screens.

This is a scan-mode record of the finished static site, not a seed. The project's own `GROUNDEDcandidate3` technical research poster, `seed:06c234abf4fb01cf`, was implemented code-first. No approved comp or catalog world was chosen; the choice is not a permanent user preference. First-surface strategy remains in `.impeccable/surfaces/docs-index-html.md` and durable product truth in `PRODUCT.md`. No `world` frontmatter or `seededFrom` sidecar claim applies.

Recorded on 2026-11-30 from `docs/style.css`, `docs/index.html`, `docs/page-template.html` and `.verification/final-brand-site-20261130`. `research/reviews/D02-design-finish.md` ends with `disposition: ship` after the icon-only recheck. The supplied `.verification/brand-finish-icon-1280.png` and `.verification/brand-finish-icon-390.png` show the repaired boundary icon without clipping; they are review evidence, not site assets. This pass did not rerun a build, detector or browser suite.

Source SHA-256 bindings:

- `docs/style.css`: `45b810071f938b85b42f599b169997d23a65b262bb6c452ed244e6fe98385606`.
- `docs/index.html`: `0ce22d896c0a62f624d009d3f9ac7096279a05cc9a0dd5c7699c73b15110d6ad`.
- `docs/page-template.html`: `a26c8520396ea9a866f75553e49b791af3f0d85fbcb95b4353dc36f65f801193`.

The finish report separately binds generated homepage `4c8b83a815ecaf2e1dbc40db3015ba0e56fa909f52b083b9b27e701a787e56ff` and generated stylesheet `d0e233f99c8357f86318be0e101afb5748bf452576c072342de3eab7107a0fcb`. Source and generated bytes are identified separately.

## Colors

A cool neutral reading field supports a decisive cobalt evidence region. Warm color has a functional focus or finding-state role. Frontmatter values are normative.

### Primary

- **Research Cobalt** (`blue`): primary actions, links, comparison field, sequence numbers and benchmark rules.
- **Deep Cobalt** (`blue-deep`): link and primary-action hover state.
- **Cobalt Wash** (`blue-pale`): observation-boundary and benchmark-limit fields, plus resource-link hover.

### Secondary

- **Burnt Orange Focus** (`focus`): keyboard outline, an interaction cue rather than a second decorative accent.

### Neutral

- **Cool Paper** (`paper`): homepage canvas.
- **Source White** (`white`): documentation canvas, compared source sheets, table body and disclosures; reversed text on cobalt.
- **Deep Ink** (`ink`): headings, reading hierarchy, code and structural rules.
- **Slate Copy** (`muted`): supporting paragraphs, metadata and captions on light ground.
- **Research Rule** (`line`): section dividers, table cells and quiet container boundaries.

Duplicate, retained-copy and capability-status colors are local semantic component treatments, not an additional brand-accent scale. The sidecar's eight-step OKLCH strips are synthesized panel previews, not shipped CSS tokens or an approved tonal palette.

### Named Rules

**The Evidence Field Rule.** Use cobalt to frame a bounded demonstration or an action. Retain the adjacent caption and qualification that explain what the evidence establishes.

## Typography

**Display Font:** Onest, with Segoe UI, Arial and generic sans-serif fallbacks.

**Body Font:** The same Onest stack.

**Label/Mono Font:** Consolas, Liberation Mono and generic monospace for excerpts, commands and identifiers; labels use Onest.

**Character:** An open humanist face provides an emphatic display and calm reading texture. The responsive, component-specific sizes do not form a single geometric ratio. Frontmatter records default wide-layout roles.

### Hierarchy

- **Display:** homepage title; its second line is cobalt at `0.82em`.
- **Headline:** main section headings; comparison and boundary headings have local sizes.
- **Title:** workflow item headings. Other local titles range around 18–23px without becoming a universal ramp.
- **Body:** general reading, limited to `74ch` where applicable. The wide hero lead uses `clamp(16px, 1.35vw, 19px)`, line-height `1.6` and a shorter `38ch` measure.
- **Label:** informative scope, status and sequence metadata. Uppercase is semantic source content; there is no universal uppercase transform or decorative-eyebrow rule.
- **Code:** source paragraphs and commands. The large fixture count uses Onest, not monospace; metric/table regions use tabular numerals.
- **Reading display / body:** documentation titles and longer reading, using the shared measure and more open body line height.

### Named Rules

**The Source Voice Rule.** Use monospace for source text, code and technical identifiers. Keep product headings, reading text and the large comparison count in Onest.

### Font provenance

`docs/style.css` embeds normal variable Onest as a WOFF2 data URL (`font-weight: 100 900`, `font-display: swap`). The official Google Fonts variable TTF was retrieved on 2026-11-29 and losslessly container-converted with fontTools 4.66.1 and Brotli 1.2.0; the stylesheet records all 876 glyphs and variable/shaping tables as retained. Its leading comment preserves the full SIL Open Font License 1.1. No runtime font CDN request is introduced.

Upstream: `https://raw.githubusercontent.com/google/fonts/main/ofl/onest/Onest%5Bwght%5D.ttf`. Original TTF SHA-256: `966c5c29b4755da84b6854d5c21dd4eaa2420225d0e9874de602de176d4a9f31`. Embedded WOFF2 SHA-256: `cb4d777c1b146887a2902ef01ba91cb3fb0c85e9804e95794eb289a1966c0782`. Copyright 2021 The Onest Project Authors. Additional record: `.verification/brand-font-provenance.json`.

## Layout

Shared header, main and footer are centered within a `1400px` maximum width and `clamp(20px, 4.5vw, 64px)` inline padding. Documentation narrows the outer container to `940px`. Heights follow content. The specific homepage story and section order remain surface strategy, not a requirement that future screens copy this composition.

The wide homepage starts with an asymmetric `1.8fr / 1fr` heading/intro grid, followed by the full-width comparison. Workflow steps and benchmark summaries use three columns; the console and reading splits use two. Ruled feature rows and the resource dock keep the larger page open. These are local content arrangements, not a repeated equal-card scaffold.

Repeated spacing is in frontmatter. Main section padding is `76px` vertically, then `56px` and `48px` as width narrows. Final homepage overrides set wide hero padding to `44px 0 24px`, heading gap to `44px` and comparison top margin to `32px`. Source-sheet padding is fluid; table cells use `19px 20px`. Documentation starts with `64px` top and `88px` bottom padding.

### Responsive behavior

- **At or below 1100px:** navigation wraps; hero proportions become `1.5fr / 1fr`; resource links become two columns; hero display becomes `clamp(2.8rem, 5.55vw, 4.5rem)`.
- **At or below 800px:** header becomes a block; navigation starts a new line; heading/intro, console and reading splits become one column. Steps and benchmark summaries remain three columns until the handset breakpoint. Hero uses `clamp(2.8rem, 7.25vw, 4.3rem)`; its final heading gap is `22px`.
- **At or below 560px:** horizontal padding is `20px`; steps, benchmark summary and resources become one column. Final homepage hero uses `clamp(30px, 8.2vw, 36px)`, line-height `1.05`, a `12px` gap and `14px 0 20px` padding. Its lead is `14px / 1.5`; scope/caption text remains `12px`.
- **Final handset comparison:** the homepage retains two equal columns with `12px` gap, `10px` source padding and a centered overlaid arrow. This overrides the earlier generic one-column rule. Figure padding is `14px`, source text `13px / 1.5` and fixture count `32px`. The superseded generic rule is not the shipped homepage behavior.
- **Tables:** focusable local scrollports retain real columns. Minimum width is `660px` for base tables, `900px` for the public benchmark and `690px` in documentation. Prose links and source identifiers wrap.
- **Handset documentation:** title `2.35rem`, body `15px / 1.9`, code `13px` and top/bottom padding `36px / 50px`. Navigation/footer wrap without a new drawer control.

## Elevation & Depth

Rules, white source sheets and pale fields establish depth. Terminal and resource-dock components explicitly have no shadow. The only observed shadow is the wide comparison field's quiet one-time entrance, not a general lifted-card scale.

### Shadow Vocabulary

- **Proof-field arrival:** `0 15px 34px #1746d114` at `min-width: 1100px`. The entrance changes saturation from `0.8` to `1` and shadow alpha from zero to the recorded final value; it does not move the layout.

### Named Rules

**The Flat Sheet Rule.** Separate ordinary sections with rules and tonal fields. The subtle desktop proof-field entrance is the observed shadow exception, not a general card-elevation scale.

The entrance runs once (`0.65s`, `cubic-bezier(.16, 1, .3, 1)`, fill mode `both`). Button background/border and resource background transitions use `0.18s ease`. Reduced-motion mode removes animations/transitions and changes smooth scrolling to automatic. No hover lift or looping motion is present.

## Shapes

Small corners soften functional containers: proof field and code highlights use the smallest radius; disclosures, tables and notes use the middle radius; actions, source sheets and callouts use the largest recorded radius. The exact three values live in frontmatter. Thin rules separate ordinary regions; workflow items and benchmark summaries use stronger `2px` top rules. The wordmark is a compact cobalt square, and the tiny status dot is circular. There is no pill or large-radius card family.

## Components

### Buttons

Direct cobalt anchor actions use white labels, a thin matching border and the control radius. Standard actions have `48px` minimum height, `14px` semibold type and a `22px` gap. Compact navigation actions use `40px` minimum height and `13px` type. Hover deepens fill and border. Final handset hero actions are `42px` high with `9px 12px` padding; homepage handset navigation actions use `32px` minimum height and `6px 10px` padding. No secondary filled button or input-field family is observed.

Anchors, summaries and focusable regions use a `3px` burnt-orange keyboard outline, `5px` offset and `2px` outline corner. Reading links have an underline offset of `0.22em`, thickening from `1px` to `2px` on hover. No disabled, error or active state is invented.

### Status labels

Non-interactive capability states use `3px 7px` padding, `12px` medium text, a thin border and the label radius. Implemented is muted green, experimental warm amber and unverified muted mauve. The state word accompanies its color; these are not selectable chips.

### Cards / Containers

Containers hold source, command or qualification content. White source sheets sit inside cobalt; duplicate excerpts use amber and retained source green. Commands use a pale blue-gray panel with ruled header/footer. Boundary and benchmark-limit callouts use cobalt wash and compact prose. There is no ornamental general-purpose card grid.

### Navigation

A wrapping inline group uses ink labels, `13px` medium type, no default underline and cobalt underline on hover. The compact action is distinct. The header has a bottom rule; the wide homepage minimum height is `96px`. Narrow navigation flows into multiple lines. Documentation shares the wordmark treatment, links to real homepage anchors and Installation, and keeps a skip link and simple footer. No current-page active styling is implemented.

### Evidence comparison

The signature figure presents two actual excerpts on source sheets, joined by an authored SVG arrow. The duplicate is labeled; an SVG check accompanies the retained-copy receipt. The count unit wraps onto its own line. The caption separates excerpt and whole-fixture totals from unmeasured outcomes. Figure heading, source text, count and qualification retain distinct hierarchies.

### Tables and disclosures

Real tables retain captions, header cells, tabular numbers and focusable local scrollports. Native `details`/`summary` controls disclose registers and source records with white fields, thin borders, blue markers, blue hover and visible focus. Open register summaries gain `22px` bottom spacing. Tables and disclosures are not flattened into decorative panels.

### Resource dock

Open destination regions have ruled divisions, cobalt titles and muted supporting text. They reflow from four columns to two to one; hover adds a pale field, without a shadow or transform. Extra resource links form a static wrapping row. No floating-dock behavior is implemented.

### Icons and assets

Comparison arrow, retained-copy check, metric arrow and repaired boundary mark are authored inline SVG; the documentation wordmark also uses SVG. Current-color strokes and bounded footprints keep them quiet. General homepage SVGs compute to `20px`, with explicit comparison/metric exceptions. The repaired boundary icon remains decorative (`aria-hidden="true"`) at `20px`. There is no icon font or external icon runtime.

Neither homepage nor documentation template contains a runtime `img`. The existing metadata social image, `docs/assets/og-context-xray.png`, is deterministic and code-rendered, not AI-generated: `1200 x 630` RGB, `41,605` bytes, SHA-256 `35bf8dfb567c6a021ebb7c059451adcdab2dd5ad4a198cc0d3e3b79cde68d338`. It uses the recorded palette, product copy and official Onest font. Its embedded `impeccable:prompt` text explicitly records code origin, not an invented image-generation prompt. Generator: `research/seo/2026-11-29/generate_social_card.py`, SHA-256 `50b2660fa46d21d51e462fa5f2cb8ee41253152ca578bdb2c35ec6aee3c7e1e8`, Python 3.14.8 and Pillow 12.3.0. Records in the same directory: `asset-provenance.md`, `social-card-origin.txt` and `asset-verification.json`. No raster was generated by this documentation pass.

**Not canonized or repaired:** source-only text-arrow adornments and terminal-head dot glyphs remain literal characters, not a reusable decorative icon vocabulary. The homepage's letter `X` and documentation's SVG wordmark also differ; this record does not invent a unified logo. These carryovers remain intact under the documentation-only scope. The former boundary glyph was repaired before the recorded SHIP verdict.

## Do's and Don'ts

### Do:

- **Do** use the recorded paper, ink and cobalt roles, and keep focus visibly distinct.
- **Do** keep captions, source boundaries and qualifications next to the evidence they describe.
- **Do** use Onest for reading and display, with monospace reserved for source and code.
- **Do** preserve native details, table captions, header cells, skip links and visible keyboard focus.
- **Do** use the shipped responsive rules, including the two-column homepage comparison on handsets and local horizontal scrolling for wide tables.

### Don't:

- **Don't** turn ruled content rows into a repeated rounded-card page scaffold.
- **Don't** add gradients, neon, glow or photographic material to this recorded research-sheet world.
- **Don't** use a simulated product screenshot as a substitute for the source evidence.
- **Don't** turn scope labels into above-heading decorative kickers or promote source-only glyph adornments into a reusable icon system.
- **Don't** present the grounded direction as a catalog world, approved comp or permanent user preference.
