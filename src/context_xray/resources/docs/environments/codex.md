# Codex

Use inventory or import a deliberately captured client request. The shipped phase skills provide manual audit guidance; they do not register a provider, install hooks, or continuously log model requests.

```text
codex --version
context-xray-audit detect .
context-xray-audit analyze . --output codex-inventory
context-xray-audit capture request.json --environment codex --output capture.json
context-xray-audit analyze capture.json --output codex-audit
```

For optional skills, explicitly select phase folders from `plugin/skills/` and copy them with their supporting references into the project skill location supported by your Codex version, such as `.agents/skills/`. Follow [Codex's skill guide](https://learn.chatgpt.com/docs/build-skills) and inspect the host's catalogue before assuming discovery succeeded. Descriptions may enter that catalogue before full skill bodies are invoked; count both costs separately. Project/global instruction discovery and precedence are described in the [AGENTS guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md). Inventory alone proves neither discovery nor loading.

## Capture choices and limits

`codex debug prompt-input` renders an initial input-list projection. The [implementation](https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/src/prompt_debug.rs) returns `prompt.input`; it does not export every request field or observe a live turn. Do not call it a full-context capture. `PreModelRequest` and `PostModelRequest` hooks expose attempt metadata rather than a request body; see [hooks](https://learn.chatgpt.com/docs/hooks#premodelrequest-and-postmodelrequest) and their [schema](https://raw.githubusercontent.com/openai/codex/main/codex-rs/hooks/src/events/model_request.rs).

Advanced operators can inspect Codex's opt-in [rollout-trace diagnostics](https://raw.githubusercontent.com/openai/codex/main/codex-rs/rollout-trace/README.md). Trace format, size limits, omissions, and same-executable replay matter. The installed 0.172.0 help exposed `codex debug trace-reduce`; native trace recording/reduction was not exercised for this release. This package does not silently enable it or infer completeness from a trace filename.

A user-configured provider can observe requests that actually reach its endpoint. That changes request routing and must be an explicit operator choice under the [provider configuration contract](https://learn.chatgpt.com/docs/config-file/config-advanced). Never redirect authenticated traffic as an automatic capture step. Client-body observation still cannot reveal provider-added instructions or unresolved server-side context.

## Observed verification

On 2026-11-29, a local Codex CLI 0.172.0 probe used a loopback-only no-auth scripted provider. It observed one POST with four input items and eight tools; a synthetic canary was preserved. No real model ran. Returned usage was scripted and provides no billing, model-quality, or real savings evidence. The source checkout records redacted transport and experiment metadata under `research/fixtures/`. The fixture is redacted, not byte-identical. The probe does not verify WebSocket history, dynamic skills, subagents, compaction, or native trace equivalence.

Sources above were retrieved 2026-11-29. Confidence is high for the stated source contracts and narrow local probe, medium-high for the unexercised diagnostic route. Public moving-branch source may differ from your installed binary. See [E-CODEX, E-BOUNDARY, and E-SKILLS](../evidence.json), [C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](../capabilities.json), and [generic import](generic.md).
