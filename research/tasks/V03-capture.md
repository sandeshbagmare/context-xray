# V03 capture compatibility, provenance, and workbook wrapping

Implemented 2026-11-29 by `fix_capture_compat`. Changes are ready for independent review; only the coordinator may mark acceptance verified. No commit, provider/model call, dependency installation, or original imported-source-file read occurred.

## Findings and corrections

The Anthropic `tool_result` parser treated missing `content` as explicit null and rejected an otherwise valid empty result. It now parses `content` only when supplied, while retaining type, tool-use identity, error flags, and other metadata as opaque segments. Explicit null, numeric, object, or malformed block content still fails validation.

The legacy OpenAI assistant `function_call` shape omitted from the content guard was rejected without `content`. The guard now permits that omission for non-null calls. Non-null legacy function calls validate their object shape and required string name/arguments, including when message content is present; calls are preserved opaquely. Optional null `function_call` remains allowed and preserved when content is supplied, but does not replace required content. This is deprecated-schema import compatibility, not a claim about live provider behavior.

Primary source checks, retrieved 2026-11-29, confidence high for the typed schema declarations:

- [Anthropic SDK ToolResultBlockParam](https://raw.githubusercontent.com/anthropics/anthropic-sdk-python/main/src/anthropic/types/tool_result_block_param.py): only type and tool-use identity are required; content is optional.
- [OpenAI SDK ChatCompletionAssistantMessageParam](https://raw.githubusercontent.com/openai/openai-python/main/src/openai/types/chat/chat_completion_assistant_message_param.py): assistant content may be omitted with tool calls or a legacy function call; legacy name/arguments are required strings.

Report provenance previously inferred a local file observation from `level='inventory'`, contradicting the serialized-import limitation that no original files were read. `Capture` now records optional `observation_method` (default `unknown`), with validated methods `unknown`, `candidate-instruction-inventory`, `supplied-request-import`, and `supplied-capture-import`. The inventory and raw-request parsers set their methods explicitly; serialized imports validate declarations against the shared enum, then always override any claimed method to `supplied-capture-import`. This preserves the imported level, text, paths, and declared timestamp without treating them as verified observations.

Report transformations and limitations derive from the recorded method. Local UTF-8/BOM decoding is described only for native inventory; serialized imports claim no original file access or decoding. Native inventory timestamps have observation scope; raw request timestamps have import scope; imported declared timestamps and undeclared observations keep unknown scope. Original capture-time verification remains unavailable.

Chromium QA found long unbroken finding messages and proposal rationales expanded the workbook width. Ordinary text now inherits `overflow-wrap:anywhere` from the body. The workbook has no CSS grids; its existing table keeps contained horizontal scrolling. Independent `browser_qa` regenerated the hostile fixture and confirmed the fix in fresh Chromium at 08:24 UTC: document width exactly 1280 at a 1280-pixel viewport and exactly 390 at a 390-pixel viewport, with all details expanded and zero overflowing paragraphs. Prior real export/security/keyboard checks still pass, with no external requests or browser errors. Evidence: `.verification/browser-qa/browser-evidence.json`, workbook digest `413a77bad216338b0c3ee88e5ec998d356833a96afd03591d241ed14af53c5de`.

## Red/green evidence

Regressions first reproduced the original omitted Anthropic result rejection, omitted legacy-call rejection, acceptance of four malformed legacy-call variants, imported inventory's false local-read method, undeclared inventory's inferred method, and incorrect inventory timestamp scope. A model-constructor regression first showed the missing observation-method interface. Independent review then prompted red/green regressions for null calls without content and malformed known observation-method declarations.

After implementation:

- `PYTHONPATH=src;tests python -m unittest test_capture test_report`: 42 tests pass, two optional file-symlink privilege skips. Actual junction tests ran. The imported-inventory regression includes a declared local method and timestamp and confirms import override, preserved text/time, unknown timestamp scope, and no local-read/BOM assertions.
- `PYTHONPATH=src python -m unittest discover -s tests`: final fresh run after all production changes: 255 tests pass, three optional symlink privilege skips, 39.474 seconds.
- Scoped Ruff check over capture/model/report and their tests: passes.
- Strict `mypy`: passes for all 14 current source modules.

Independent reviewer notifications sent to `final_code_review` and `browser_qa`; their separate review files own independent results. Other workers continue integration, so these results describe the source snapshot checked here, not a final rebuilt distribution or live host/provider validation.
