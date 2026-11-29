# Choose an observation path

Start with the Python CLI and the files or request artifact you intentionally supply. Host detection identifies candidates; it does not verify that a host loaded each file or that a capture contains every model input. Portable phase skills are optional manual additions. No live hook is enabled by default.

| Environment | Shipped path | Researched native surface | Runtime evidence |
|---|---|---|---|
| [Codex](codex.md) | Inventory, explicit request import, portable skills | Partial debug renderer, diagnostic traces, configured provider transport | Local 0.172.0 loopback request probe; scripted receiver, no model |
| [Claude Code](claude-code.md) | Inventory, explicit request import, portable plugin skills | Prompt/skill/session Mods; guarded engine HTTP access | Local CLI version 2.1.332 only; mod capture untested |
| [OpenCode](opencode.md) | Inventory, explicit request import, portable skills | Version-specific V2 context/HTTP/WebSocket hooks | Documentation and source only |
| [Cursor](cursor.md) | Inventory, explicit request import, manually selected skills | Prompt, attachment, tool, and lifecycle events | Documentation and source only |
| [Copilot](copilot.md) | Inventory, explicit raw-request import, portable skills | VS Code Chat Debug View and request exports | Documentation and source only; no CLI/cloud equivalence claim |
| [Generic JSON](generic.md) | Validated one-call request import | Whatever export the operator can legitimately obtain | Determined by supplied artifact and its provenance |

Use a host's own export or diagnostic mechanism only when available and appropriate to your installed version. The native extension mechanisms are reference material: this Python package does not register JavaScript/TypeScript capture adapters. A client request still cannot establish provider-final context.

Updated 2026-11-29. Host contract claims have high confidence where official documentation and actual source agree; runtime compatibility remains unverified except for the narrow Codex probe. Sources, dates, confidence, and qualifications: [E-CODEX, E-CLAUDE, E-OPENCODE, E-CURSOR, E-COPILOT, E-BOUNDARY, E-SKILLS](../evidence.json). Implementation and test status: [C-INVENTORY, C-REQUEST, C-SKILLS, C-HOST-NATIVE](../capabilities.json). Continue with [installation](../installation.md) or [limitations](../limitations.md).
