# V02 cache identity regression repair

Author evidence, 2026-11-29. Independent review and task verification remain with the coordinator.

## Cause

`CacheTests.test_key_uses_full_capture_structure_not_only_text` constructed
`replace(self.capture, payload_complete=True)` from an inventory capture. Current
`Capture.__post_init__` correctly rejects this combination: inventory and partial
traces cannot establish complete client payloads. The exception occurred while
building the tuple of variants, before any cache identity assertions ran.

Reproduced with `PYTHONPATH=src python -B -m unittest discover -s tests -p test_cache.py -v`:
13 test methods, one error at `tests/test_cache.py:66`, raising
`ValueError: inventory/partial traces cannot establish complete client payloads`
from `src/context_xray/models.py:132`.

## Change

Only `tests/test_cache.py` changed outside this report. Removed the invalid
inventory variant and retained the other capture-structure comparisons. Added
`test_key_includes_client_request_payload_completeness`, comparing two valid
client-request captures that differ only in `payload_complete`. Changing both
capture level and completeness in one comparison would not independently protect
the completeness field, so this case has its own assertion.

Production capture validation and cache implementation were not edited. No
dependencies, fixtures, or commits were added.

## Local evidence

Run from the project root; set `$env:PYTHONPATH = 'src'` in PowerShell before
unittest commands. The full-suite run also set `$env:PYTHONDONTWRITEBYTECODE = '1'`.

| Check | Result |
| --- | --- |
| `python -B -m unittest discover -s tests -p test_cache.py -v` | 14 tests passed in 0.374 seconds |
| `python -m ruff check tests/test_cache.py` | All checks passed |
| `python -m ruff format --check tests/test_cache.py` | One file already formatted |
| `python -B -m unittest discover -s tests` | 205 tests, OK with 3 skips, in 23.180 seconds |

A runtime-only mutation check removed `payload_complete` from the capture data
passed to hashing. The new test then failed with equal keys, as intended. The
harness required exactly one assertion failure and zero errors; no production
file was modified. Reproduction after setting `PYTHONPATH=src`:

```python
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, "tests")
from context_xray import cache
from context_xray.models import Capture

original_asdict = cache.asdict

def omit_payload_completeness(value):
    document = original_asdict(value)
    if isinstance(value, Capture):
        document.pop("payload_complete")
    return document

suite = unittest.defaultTestLoader.loadTestsFromName(
    "test_cache.CacheTests.test_key_includes_client_request_payload_completeness"
)
with patch.object(cache, "asdict", side_effect=omit_payload_completeness):
    result = unittest.TextTestRunner(verbosity=2).run(suite)
assert not result.errors and len(result.failures) == 1
```

The mutation existed only within that process. The focused suite passed against
the unmodified cache implementation. The full run's three skips are not passes;
this author check does not establish their coverage or replace independent review.
