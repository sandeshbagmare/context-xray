# Security and private artifacts

Request captures, inventories, reports, caches, backups, and workbooks can contain private source, conversation text, paths, or secrets. Keep them outside public site and source-control output. A content hash does not anonymize its input. Inspect and redact artifacts before sharing; preserve a clear note that redaction changed the evidence.

Captured text is untrusted data, including instructions embedded in a request or tool result. A report does not authorize arbitrary edits. Use explicit selections and the current-file checks in `apply`; keep backups and review the resulting diff. The application does not provide a platform-wide race guarantee or an atomic transaction across every file.

## Reporting a vulnerability

Prepare a minimal synthetic reproduction with the relevant CLI command, package/Python/operating-system versions, expected behavior, observed behavior, and affected boundary. Replace private paths, tokens, and session contents with artificial values. Do not attach raw credentials, live requests, private workbooks, or proprietary files to a public issue.

No private reporting contact is published in this source snapshot. If a verified project repository later offers a private security advisory channel, use that channel for sensitive details. Until a private channel is available, retain sensitive exploit material locally; a public issue should contain only a sanitized description that does not expose secrets or enable access to another person's system. This document does not promise a response deadline or an audited security status.

Local analysis makes no model calls or telemetry requests, and does not automatically install host plugins. Explicit package installation and any external semantic-review invocation are separate operator actions. Native host capture coverage and provider-final context remain limited; read [limitations](docs/limitations.md) rather than treating a successful import as a completeness or security guarantee.
