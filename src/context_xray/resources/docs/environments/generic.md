# Import an explicit request

Use this route when you already have a JSON request exported through an authorized client diagnostic or your own application. Context X-Ray Audit imports the file you name. It does not discover credentials, intercept a session, or prove the artifact's provenance.

```text
context-xray-audit capture request.json --environment generic --output capture.json
context-xray-audit analyze capture.json --output audit
```

`python -m context_xray` is the equivalent module entry point. Keep the original export and note its client version, capture time, request identifier, transport, and whether it is a full client body or a partial projection. Redact secrets before sharing any output. Redaction changes the artifact: describe it as redacted rather than byte-identical.

Import one request at a time. A multi-call debug export requires deliberate extraction of a supported single-call artifact; do not concatenate messages from unrelated calls. A transport frame that refers to server history is incomplete without that state. Unsupported shapes should fail with an actionable error rather than being silently treated as a complete request.

Read the emitted limitations. The import can account for supplied textual instructions, messages, and tool data only to the extent that the supported shape exposes them. JSON-pointer provenance does not identify the original local file. Media, omitted fields, hidden provider content, and unresolved history remain unknown. Even a complete client body is a client-boundary observation.

For a local project without an export:

```text
context-xray-audit detect .
context-xray-audit analyze . --output inventory-audit
```

This inventories supported instruction candidates. It does not turn them into an observed request. Use the report to review the text, not to assert an effective total context budget.

Updated 2026-11-29. The boundary distinction is supported by the [Codex agent-loop engineering account](https://openai.com/index/unrolling-the-codex-agent-loop/) and [current client implementation](https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/src/client.rs) (high confidence for the distinction, version-sensitive source). See [E-BOUNDARY and E-SAFETY](../evidence.json), [C-REQUEST and C-INVENTORY](../capabilities.json), and [limitations](../limitations.md).
