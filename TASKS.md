# Builder task queue

Only the coordinator edits this file. Agents write research/tasks/<ID>.md and research/findings/<ID>.md; the coordinator merges. Done means output exists; verified requires another reviewer.

| ID | Description | Owner | State | Dependencies | Output |
|---|---|---|---|---|---|
| R01 | Claude Code/Codex mechanisms and limits | host-a | done | none | research/findings/R01.md |
| R02 | OpenCode/Cursor/Copilot mechanisms and limits | host-b | done | none | research/findings/R02.md |
| R03 | Context techniques and semantic methods | techniques | done | none | research/findings/R03.md |
| R04 | Domain tooling and routing catalogue | prior-art | done | none | research/findings/R04.md |
| R05 | SDLC teams source/security review and trial | teams | done | none | research/findings/R05.md |
| R06 | Python standards, packaging, tool choice | standards | done | none | research/findings/R06.md |
| R07 | Capture privacy/threat model and adversarial research | security | done | none | research/findings/R07.md |
| R08 | Novelty and completeness/factual sweep | fresh reviewer | done | R01-R07 | research/findings/R08.md |
| R09 | Publication preflight | release | done | none | research/findings/R09.md |
| D01 | Exploration report, architecture, build plan | coordinator | verified | R08 | docs/architecture.md, research/reviews/D01.md |
| I01 | Typed models, capture, attribution, detection | implementer | verified | D01 | src/context_xray/, research/reviews/I01.md |
| I02 | Local analyzers and labeled evaluation | implementer | done | D01 | src/context_xray/, research/tasks/I07.md |
| I03 | Safe changes, workbook, cache and accounting | implementer | done | D01 | src/context_xray/, research/tasks/I03.md |
| I04 | CLI, benchmark and regression | coordinator | done | I01-I03 | src/context_xray/cli.py, research/reviews/I04.md |
| I05 | Skills, manifests, docs site and sync checks | docs | done | D01 | plugin/,docs/ |
| I06 | Redacted local Codex transport probe | host-probe | done | I01 | research/reviews/I06.md |
| I08 | Package artifacts and installed resources | release | done | I05 | research/tasks/I08.md, research/reviews/I08-backend.md |
| V01 | Independent implementation reviews | reviewers | done | I01-I05 | research/reviews/ |
| V02 | Fresh code/security/acceptance/browser/publication sweep | final reviewers | verified | V01 | research/reviews/V02-*.md |
| V03-CLI | Preserve inputs and validate all output writes | fix_cli_outputs | verified | V02 | research/tasks/V03-cli.md, research/reviews/V02-code.md |
| V03-CACHE | Correct invalid cache fixture without weakening capture validation | fix_cache_test | verified | V02 | research/reviews/V02-cache-test.md, research/reviews/V02-code.md |
| V03-PERF | Linear prompt-field scan preserving exact findings | fix_analyzer_perf | verified | V02 | research/tasks/V03-performance.md, research/reviews/V02-code.md |
| V03-CAPTURE | Supported shapes, imported provenance, workbook wrap | fix_capture_compat | verified | V02 | research/tasks/V03-capture.md, research/reviews/V02-code.md, research/reviews/V02-browser.md |
| V03-SEMANTIC | Full captured-evidence and intent review handoff | semantic_complete | verified | V02 | research/tasks/V03-semantic.md, research/reviews/V04-final-sweep.md |
| V03-DOCS | Reviewed-content gate and independent source approval | docs_final,docs_source_review | verified | V02 | research/tasks/V03-docs.md, research/reviews/V03-docs-content.json |
| V04-COST | Actual-project-derived net text scenarios | project_cost_benchmark | verified | V03-DOCS | research/tasks/V04-cost.md, benchmarks/project-net-cost.md |
| V04 | Final report and independent acceptance addendum | coordinator,acceptance_review | verified | V03-CLI,V03-SEMANTIC | FINAL_REPORT.md, research/reviews/V02-acceptance.md |
| V04-SWEEP | New independent cross-component adversarial sweep | fresh_final_sweep | verified | V03-* | research/reviews/V04-final-sweep.md |
| V04-EMPTY | Accept legitimate empty existing-finding semantic evidence | semantic_complete,fresh_final_sweep | verified | V04-SWEEP | research/tasks/V03-semantic.md, research/reviews/V04-final-sweep.md |
| V04-FIXTURE | Make browser research generator JSON equality reproducible | browser_qa | verified | V02 | research/reviews/V02-browser.md |
| V05 | Final sync/build/install and complete checks | package_verify,coordinator | verified corrected source | V03-CLI,V03-SEMANTIC | research/reviews/V02-packaging.md; exact immutable artifact outcome recorded separately |
| P01 | Publish repository and Pages | publication_preflight,coordinator,publication_actions_check | verified | V04,V05 | research/reviews/V02-publication.md, research/reviews/P01-workflow.md |
| P02 | Correct portable link-test cleanup exposed by hosted Linux | fix_capture_compat,coordinator | verified | P01 | hosted CI 46245382389: both platform jobs passed |
| D02 | Read complete product context, brief and refactor site layout | coordinator,brand readers,independent design reviewer,documenter | verified local design/source/browser scope | P01 | PRODUCT.md; DESIGN.md; .impeccable/design.json; research/reviews/D02-design-finish.md |
| B02 | Evaluate five pinned public AI repositories with ten agents | five operator/reviewer pairs,coordinator | verified bounded inventory scope | P02 | benchmarks/public-repositories-2026-11-29.json and .md; research/reviews/B02-public-repositories.md |
| S01 | Pinned SEO skills, full local audit and priority metadata/discovery fixes | seo specialists, independent factual/code reviewers,coordinator | verified local scope | D02 source freeze | research/seo/2026-11-29/installation.md; after/AFTER-AUDIT.md; research/reviews/S01-seo-factual.md |

V05 verifies the corrected runtime/assets and installed-source snapshot. Its final archival rerun embeds these ledgers and reviewers without rewriting them after build; exact final outcomes and hashes are recorded in ignored verification evidence and dist/SHA256SUMS.txt. This does not close the unchecked original-product acceptance criteria in STATUS.md.
