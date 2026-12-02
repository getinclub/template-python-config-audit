# The Config Audit That Blamed the Wrong Layer

The offline settings audit claims that the base supplied all three effective settings. The locked review disagrees. Repair only `audit_config(layers)` in `audit.py`. Leave the existing validator, fixture and tests unchanged.

```sh
python monitor.py
python -m unittest discover -v
```

Starter monitor: 3 fields reviewed, 3 mismatches and exit 1. Passing monitor: 3 fields reviewed, zero mismatches and exit 0. Use Python 3.11+ and its standard library. No packages, services, credentials or network are required. Open your PR against main with local test evidence and a brief explanation of how you preserved the contract.

## Exact contract

- Input is a read-only-by-convention mapping of up to three optionally present layers: `base`, `environment`, `job`, in **increasing** priority. Outer and inner insertion order have no effect.
- Each layer is a mapping of the independent fields `max_retries` (exact int 0–10), `review_enabled` (exact bool), and `queue_label` (exact str, length 0–24 Python characters). This deliberately flat schema does not recursively merge nested objects.
- A field **missing** from a layer makes no declaration. An explicit `None` **clears** the field and masks lower declarations; a higher concrete value can still replace that clear. Zero retries, false review, and an empty label are explicit values, not missing.
- Return a fresh dict with all three fields in schema order. Under each, return a fresh dict with exactly `state`, `value`, and `source`.
  - The highest-priority declaration is concrete: `state="set"`, the exact typed value, and its layer name.
  - The highest-priority declaration is null: `state="cleared"`, `value=None`, and the clearing layer name.
  - No declaration anywhere: `state="unset"`, `value=None`, `source=None`.
- Even if a higher declaration yields the same value as a lower one, the higher layer still owns provenance.
- Use the supplied full-input validator before creating the report. Invalid mappings/types raise `TypeError`; unknown names or out-of-range values raise `ValueError`. A higher declaration never hides a malformed lower declaration.
- Do not mutate input, require writable inputs, retain cross-call state, or let callers corrupt a later result by modifying an earlier report.

This is an authored audit projection, not a file parser, patch application, deployment engine, or production settings integration.
