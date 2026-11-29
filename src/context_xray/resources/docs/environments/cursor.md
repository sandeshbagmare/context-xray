# Cursor

Inventory supported instruction candidates or import a request you exported explicitly. This package does not install Cursor hooks or claim reconstruction of Cursor's final model request.

```text
context-xray-audit detect .
context-xray-audit analyze . --output cursor-inventory
context-xray-audit capture request.json --environment cursor --output capture.json
context-xray-audit analyze capture.json --output cursor-audit
```

Record your installed Cursor version from the application. For optional phase guidance, select skill folders from `plugin/skills/` and copy them with supporting references only to a location confirmed by the current [Cursor skills documentation](https://cursor.com/docs/skills). Do not assume that another host's discovery directories work in your version. Confirm discovery and measure descriptions separately from invoked bodies.

## What hooks and files establish

Cursor's [hooks reference](https://cursor.com/docs/hooks) describes prompt, attachment, tool, compaction, and session events. `beforeSubmitPrompt` exposes a user prompt and attachment paths and supports allow/block; that payload is not the complete system/history/tools request. Cursor's own [cookbook README](https://raw.githubusercontent.com/cursor/cookbook/main/hooks/README.md) and [audit implementation](https://raw.githubusercontent.com/cursor/cookbook/main/hooks/.cursor/hooks/audit-log.sh) illustrate partial audit metadata and truncated previews. Such an audit log cannot be treated as a lossless model context.

[Rules](https://cursor.com/docs/rules) can depend on globs, descriptions, always-apply settings, and manual invocation. `.cursor/rules/*.mdc` and AGENTS.md therefore provide candidate inventory rather than per-call loading evidence. [Custom subagents](https://cursor.com/docs/subagents) are an optional review surface; isolated execution does not establish zero cost or improved accuracy.

The portable phase instructions are not a native [Cursor plugin bundle](https://cursor.com/docs/plugins). No full-provider-request hook was established by the public surfaces researched. If you have an authorized client request export, use [generic import](generic.md) and disclose its stage and omissions. A partial hook event should remain labeled partial.

Updated 2026-11-29. Confidence is high for the researched hook payload/source contract, medium for instruction discovery, untested skill placement, and the bounded absence finding. No Cursor real session was captured. See [E-CURSOR, E-BOUNDARY, and E-SKILLS](../evidence.json), [C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](../capabilities.json), and [limitations](../limitations.md).
