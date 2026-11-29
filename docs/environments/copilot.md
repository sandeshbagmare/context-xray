# GitHub Copilot

Keep VS Code, CLI, and cloud observations separate. This integration supports inventory and explicitly supplied raw-request JSON. It does not claim that those three surfaces expose equivalent context.

```text
context-xray-audit detect .
context-xray-audit analyze . --output copilot-inventory
context-xray-audit capture request.json --environment copilot --output capture.json
context-xray-audit analyze capture.json --output copilot-audit
```

For optional phase skills, manually select folders from `plugin/skills/`, retaining supporting references, for a location supported by your installed surface. GitHub's [customization reference](https://docs.github.com/en/copilot/reference/customization-cheat-sheet) documents project skill locations including `.github/skills/` and `.agents/skills/`. Verify discovery rather than inferring it from file presence. Skill descriptions may cost context before invocation.

## VS Code request diagnostics

VS Code documents **Developer: Show Chat Debug View** for inspecting instructions, context, messages, tools, and responses. Use this [native diagnostic view](https://code.visualstudio.com/docs/agents/agent-troubleshooting/chat-debug-view) manually on an appropriate synthetic session. Record the editor/extension versions and distinguish a raw client body from the view's prompt log.

Current [VS Code source](https://raw.githubusercontent.com/microsoft/vscode/main/extensions/copilot/src/extension/log/vscode-node/requestLogTree.ts) contains prompt-log exports and a raw-request display command. These internal command IDs are source evidence, not stable automation APIs. The [JSON export implementation](https://raw.githubusercontent.com/microsoft/vscode/main/extensions/copilot/src/extension/log/node/chatLogExport.ts) has multiple prompts/logs and varying record shapes; it does not guarantee complete wire tools in every entry.

Import a supported single raw request. A whole prompt-log archive requires deliberate extraction and per-call validation; do not flatten its calls into one request. The CLI must reject unsupported export shapes rather than treating them as complete. No live VS Code export was exercised in this release's host research.

## CLI and cloud

GitHub's [hooks reference](https://docs.github.com/en/copilot/reference/hooks-reference) describes lifecycle hooks and surface-dependent execution. A prompt-submitted event's prompt, working directory, session identifier, and timestamp do not establish the assembled model request. This package ships no `.github/hooks` registration. Repository instruction files are inventory candidates until actual loading is observed.

Updated 2026-11-29. Confidence is high for the researched VS Code diagnostic/source mechanisms, medium for installed availability and CLI/cloud customization contracts. Runtime capture remains unverified. See [E-COPILOT, E-BOUNDARY, and E-SKILLS](../evidence.json), [C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](../capabilities.json), and [generic import](generic.md).
