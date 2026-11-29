# OpenCode

Use the Python inventory and explicit request-import routes. This package does not register OpenCode's native JavaScript/TypeScript plugin hooks.

```text
opencode --version
context-xray-audit detect .
context-xray-audit analyze . --output opencode-inventory
context-xray-audit capture request.json --environment opencode --output capture.json
context-xray-audit analyze capture.json --output opencode-audit
```

For portable phase guidance, manually select skill folders from `plugin/skills/` and retain their supporting references when copying to `.agents/skills/` or `.opencode/skills/`, as supported by your installed version. Each skill needs its `SKILL.md`. The [skill documentation](https://opencode.ai/docs/skills/) describes on-demand loading and relative resources. Verify discovery before assuming installation worked. Description/catalogue text can still have context cost before invocation.

## Version and capture boundaries

Record the installed version. Current research found V2 `Plugin.define({ id, setup(ctx) })` and session hooks; [migration documentation](https://opencode.ai/docs/build/plugins/migrate-v1/) warns that V1 hooks do not automatically run in V2. A V1 snippet from a cached search result is insufficient to configure V2.

The [V2 server-plugin contract](https://opencode.ai/docs/build/plugins/server/) distinguishes assembled `context` from later transformations, native HTTP requests, and experimental WebSocket frames. Source [session types](https://raw.githubusercontent.com/anomalyco/opencode/v2/packages/plugin/src/promise/session.ts) distinguish primary, compaction, title, and generate requests. An assembled snapshot is not proof of the outgoing body; an incremental frame is not proof of complete state. Preserve request kind, stage, and boundaries in any external export.

Native [plugin installation](https://opencode.ai/docs/plugins/) is separate from copying portable skills and is outside this Python integration. Do not enable a context-producing adapter solely to run a local audit. [Instruction discovery](https://opencode.ai/docs/instructions/) and [compaction](https://opencode.ai/docs/compaction/) also make file inventory and cumulative session history unsuitable as a per-request context total.

Updated 2026-11-29; no installed OpenCode session was exercised. Confidence is high for the researched V2 documentation/type distinctions, medium for a particular untested installation or instruction-loading outcome. Public V2 source is moving. See [E-OPENCODE, E-BOUNDARY, and E-SKILLS](../evidence.json), [C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](../capabilities.json), and [generic import](generic.md).
