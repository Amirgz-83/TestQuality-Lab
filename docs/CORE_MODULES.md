# Core Benchmark Implementation

Author: Amirhossein Goudarzi

- Project: TestQuality Lab (TQL-001)
- Task: TASK-012
- Design reference: `SOFTWARE_ARCHITECTURE.md` (commit `37f8f5a`)
- Status: Implementation with preliminary development checks; formal test suites and pilot pending.

## Purpose

The benchmark consists of three synthetic, deterministic Python functions with no third-party runtime dependencies. They provide distinct decision structures for comparing structural coverage and mutant detection under a controlled input-selection design. They do not represent production systems or establish generalizability to industrial faults.

## Contract traceability

| Module | Public entry point | Main behavior | Invalid input behavior |
| --- | --- | --- | --- |
| `validator.py` | `validate_registration(age, username, password)` | ASCII registration constraints; inclusive age and length bounds | Wrong types: TypeError; invalid correctly typed values: False |
| `pricing.py` | `calculate_total(unit_price_cents, quantity, member)` | Integer cents; volume and membership discounts; floor rounding | Wrong types: TypeError; out-of-domain integers: ValueError |
| `intervals.py` | `overlap_days(start_a, end_a, start_b, end_b)` | Inclusive Gregorian date overlap, strict ASCII format | Wrong types: TypeError; invalid dates or reversed intervals: ValueError |

The implementation retains the functional contracts defined in the architecture. Boolean values are rejected as integer inputs. The validator handles synthetic strings only; it is not a production security policy. Monetary arithmetic uses integer cents. Date logic does not depend on the system clock.

## Preliminary engineering verification

The development smoke checks in `tests/smoke_core.py` cover representative examples, selected boundary conditions, invalid inputs, type checking and inclusive date overlap. Expected values are derived from the written contracts rather than generated from the target functions. These checks are not the frozen experimental suites and must not be counted as main study data. Passing them is not a proof of correctness.

Run in Windows PowerShell from the repository root with the existing virtual environment:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location).Path 'src'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p smoke_core.py -v
```

The smoke checks use only the standard library. Package installation, dependency locking, independent oracles, formal unit and boundary test suites, property-based input generation, and mutation-engine validation are subsequent tasks. The main study has not begun and no empirical findings are claimed.

## Reproducibility

The source package uses the `src` layout. `pyproject.toml` records the package identity and targets Python 3.12. This task uses the local source path for smoke checks without downloading dependencies. The milestone version remains 0.2.0 until the implementation phase is released. GitHub preserves the implementation and future experimental evidence; Google Drive preserves academic summaries and milestone snapshots derived from that evidence.
