# Claude Code

The shipped integration is portable phase skills plus explicit request import. It includes a Claude plugin manifest, without live hooks or Mods registration. Analysis runs in Python; it does not claim native engine-body capture.

```text
claude --version
context-xray-audit detect .
context-xray-audit analyze . --output claude-inventory
context-xray-audit capture request.json --environment claude --output capture.json
context-xray-audit analyze capture.json --output claude-audit
```

To inspect and load the portable plugin for a chosen session, run from the source checkout:

```text
claude plugin validate ./plugin --strict
claude --plugin-dir ./plugin
```

These are manual host commands from the [manifest validation reference](https://code.claude.com/docs/en/plugins/manifest-reference#validate-the-manifest) and [CLI reference](https://code.claude.com/docs/en/cli-reference); validation/load success must still be checked on your installed version. Alternatively select phase skill folders and retain supporting references when copying them into a supported skill location. See [Claude's skill documentation](https://code.claude.com/docs/en/skills). Installing skills can add description text to discovery context before full bodies are invoked.

## Native surfaces are reference material

Claude's [Mods API](https://code.claude.com/docs/en/plugins/mods/reference) exposes prompt composition, expanded skill text, session messages, tool descriptions, and request lifecycle. Rich structured access does not by itself prove the final serialized request. Later handlers, dynamic expansion, subagent access, snapshot reuse, and bounded reads matter. These contracts are also visible in the [public type declarations](https://raw.githubusercontent.com/anthropics/claude-code/main/mods/types/claude-code.d.ts).

Engine `http.fetch` observation has a separate [guarded contract](https://code.claude.com/docs/en/plugins/mods/reference#fields-on-claude-codes-own-httpfetch-requests): support is version dependent and the built-in guard restricts engine HTTP access to organizational mods where it applies. The portable plugin does not implement this JavaScript/TypeScript bridge or bypass that guard. A complete client body would still leave provider-final content unknown.

Settings hooks provide event-specific observations. `InstructionsLoaded` can identify some loaded files, but its [documented payload and scope](https://code.claude.com/docs/en/hooks#instructionsloaded) are different from a request snapshot. Session history alone cannot identify one complete current model call. [Compaction](https://code.claude.com/docs/en/context-window#what-survives-compaction) also changes the retained context.

## Verification status

The local executable reported Claude Code 2.1.332 on 2026-11-29. No native mod capture, plugin load, or live-session equivalence test is claimed. Before relying on native observation, test a synthetic instruction canary, dynamic skill, tool result, subagent, and compaction on your exact version; record which fields are unobserved. Do not reconstruct a saved request by calling prompt composition afresh and assuming identity.

Sources retrieved 2026-11-29. Confidence is high for documented API/type agreement, with runtime coverage unverified. See [E-CLAUDE, E-BOUNDARY, and E-SKILLS](../evidence.json), [C-INVENTORY, C-REQUEST, C-SKILLS, and C-HOST-NATIVE](../capabilities.json), and [generic import](generic.md).
