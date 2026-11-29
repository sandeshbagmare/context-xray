# Project-derived net text cost

Run from the repository root (OUTPUT must not already exist):

```powershell
python tools/benchmark_project.py --output OUTPUT
```

Unit: `count_text`, method `utf8_bytes_div4_ceiling`. Every count below is a deterministic text estimate, not provider tokens. No provider billing or task-semantic quality experiment was run; provider_request_tokens, provider_dollars, net_dollars and task_semantic_quality are null in the machine result.

The temporary fixture contains the actual AGENTS.md snapshot, seven shipped phase skills, their registration policies, the plugin manifest and two shared registries. The eight recognized instruction/skill files form candidate inventory. Only AGENTS.md is declared loaded baseline instruction text. File presence is not evidence of a host loading it.

The controlled mutation duplicates the final existing plain AGENTS paragraph adjacent to itself. Its synthetic mutation label, paragraph and source line are in the JSON. The normal inventory → analyze → propose → explicitly selected apply workflow restores the exact original AGENTS bytes and verifies its backup. Unselected snapshot bytes stay unchanged.

Formula: `N * observed instruction reduction - catalog - invoked body - explicit reference reads`.

Declared text load, not a captured host request. Selected description is charged in catalog only; YAML frontmatter is excluded from invoked body. Registration policies/plugin manifest are provenance only and are not declared model-visible text.

The declared catalog is exactly the seven `- name: description` lines embedded in JSON, counted as one string. The invoked skill is context-xray-optimization. The two explicit reference reads charge each complete shared registry once; scoped reads could be smaller. This declared load is a reproducible scenario, not observed host prompt assembly.

| Case | Instruction before → after | Reduction | Catalog | Invoked body | References | Net at N=1 | One-time breakeven N | Local seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| unmodified-cli-only | 245 → 245 | 0 | 0 | 0 | 0 | 0 | 1 | 0.095503 |
| unmodified-declared-skill-load | 245 → 245 | 0 | 216 | 449 | 4939 | -5604 | none | 0.082340 |
| injected-duplicate-declared-skill-load | 353 → 245 | 108 | 216 | 449 | 4939 | -5496 | 52 | 0.107928 |

Breakeven assumes the same observed instruction reduction in N subsequent requests and all stated audit/catalog/body/reference overhead paid only once. This is an amortization scenario, not evidence of host reuse or caching. If the same overhead recurs each request, net per request remains the N=1 value.

Report/tool output, user messages, system/host wrappers, extra invocations/reads, conversation history, provider state and media are outside this declared accounting boundary; additional overhead would lower net text savings.

Byte restoration/backup checks verify this controlled edit only; no task-semantic quality or provider billing experiment was run.

Measured local runtime: 0.372676 seconds on Windows, Python 3.14.8. Runtime varies by machine/run; text results and hashes are deterministic for identical input/implementation bytes. Local model/network calls: 0/0.

Exact input provenance (full source text is embedded in project-net-cost.json):

| Source | UTF-8 bytes | SHA-256 |
|---|---:|---|
| AGENTS.md | 980 | `d6456720089bbb2fe35594ae1b0662908f0158efd852ae26be6d82fa85fa873c` |
| plugin/skills/context-xray-analysis/SKILL.md | 2287 | `83792d6bacacab1a37f402689009172944d45226dbd0d31cfc0b137f0a8280f6` |
| plugin/skills/context-xray-analysis/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-capture/SKILL.md | 1759 | `46f324698c9864a40394f75d1ace1240592b9aa84e447feb7f5e435ccbd9d95a` |
| plugin/skills/context-xray-capture/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-contradiction-review/SKILL.md | 3084 | `b158a69b6b7f9b1e02fb39b28df4e0cf90aaa2f959f4e497b2e93769b213780f` |
| plugin/skills/context-xray-contradiction-review/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-optimization/SKILL.md | 1939 | `b0b285c0c343a347165df6ef170dc7c6a8c6e2a845bfaf689be16175cf7eb137` |
| plugin/skills/context-xray-optimization/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-regression/SKILL.md | 1865 | `56a5045addaa8cdb15dedd3609203e830edd07b012bcf5e73d8d0fb7a14268d8` |
| plugin/skills/context-xray-regression/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-reporting/SKILL.md | 1897 | `e2f2f0bb5bc2978c5a7fd58b524519e736f65a9d8005f294084c99eb75990b98` |
| plugin/skills/context-xray-reporting/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/skills/context-xray-routing-review/SKILL.md | 1842 | `070592cf22f505091275732d2b1d7d6d39b92a0591dc9c0d54f22193f02b86e5` |
| plugin/skills/context-xray-routing-review/agents/openai.yaml | 43 | `a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94` |
| plugin/references/context-xray-audit/capabilities.json | 5707 | `45d319b1651d9be4c2632d701cbd17f8cf5db789b0bac0c1fadfed41cf9de16b` |
| plugin/references/context-xray-audit/evidence.json | 14047 | `b56bc575b5f4e16a290e4d143ac59ef98360296b8539de1388e95af521b267bc` |
| plugin/.claude-plugin/plugin.json | 220 | `4f7b187d7a12352f4217eebff217e24e3bc6ea76bfa74e0f4b522e50a812e857` |

Rerun after changes to source snapshots or implementation; the JSON also records implementation hashes. This partially addresses P5.3 with a reproducible offline net text estimate with zero and negative cases. It supplies no provider billing proof and no evidence of task quality preservation.
