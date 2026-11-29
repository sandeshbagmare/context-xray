# Contributor instructions

Product and builder workflow are separate. Builder state lives in STATUS.md, TASKS.md, DECISIONS.md, FINDINGS.md and research/. Read status and tasks when resuming.

Evidence: link external behavioral claims to dated sources with confidence; prefer multiple independent kinds. Otherwise record a reproducible local experiment or omit the claim. Never equate transcripts or file inventory with the final model request. Never report estimated tokens as provider-exact usage. Experimental semantic findings must be labeled.

Write typed Python in small cohesive modules. Validate external data. Local analysis must not make model/network calls. No automatic edits, third-party installs, telemetry, or context injection. Changes require explicit selections and stale-file checks. Keep fixtures synthetic or clearly provenance-labeled; never commit secrets or private sessions. Different agents review author outputs; only coordinator marks tasks verified.
