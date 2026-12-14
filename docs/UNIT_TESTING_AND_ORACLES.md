# Unit Testing and Specification-Derived Oracles

- Project: TestQuality Lab (TQL-001)
- Project owner: Amirhossein Goudarzi
- Research area: Empirical Software Engineering
- Benchmark baseline: `1d97880` (v0.2.0 development)
- Date: 2026-12-14
- Status: Engineering verification; main experiment pending

## Purpose

Establish an independent reference mechanism for assigning expected outcomes before mutation evaluation. Development checks are kept separate from the experimental input-generation strategies. The functional contracts in [Software Architecture](SOFTWARE_ARCHITECTURE.md) remain authoritative.

## Oracle design

| Module | Benchmark approach | Reference approach |
| --- | --- | --- |
| Registration | Sequential character and range checks | ASCII regular expressions and membership in the allowed age range |
| Pricing | Conditional discounts and integer arithmetic | Quantity-indexed payable-rate table and exact rational arithmetic |
| Intervals | Strict parsing and endpoint arithmetic | Component parsing, Gregorian ordinal conversion, and set intersection |

The oracle module uses only the standard library and does not import or execute benchmark code. The reference and target implementations still share the specification, Python runtime and Gregorian calendar library; implementation diversity reduces but does not eliminate correlated errors. The explicit interval sets are deliberately simple rather than optimized, and their cost is not included in the timed target evaluation. Expected outcomes must be prepared before timing and mutation evaluation.

## Outcome format

`expected_outcome(module, args)` uses module keys `validator`, `pricing`, `intervals`. It returns JSON-compatible records such as `{"kind": "return", "value": 636}` or `{"kind": "exception", "type": "ValueError"}`. The future runner must compare exact return types as well as values (Python otherwise treats `True` and `1` as equal), and exact expected exception types. Unknown module keys and malformed case containers/arity propagate as harness errors. Only specification-defined TypeError and ValueError are encoded; other exceptions propagate. The main runner and isolation are not implemented in this task.

## Verification approach

Forty manually specified contract fixtures (13 registration, 14 pricing, 13 interval) are evaluated against both the benchmark and reference implementations, independently of each other. Six test methods group these 80 fixture evaluations with `subTest`. Nine additional test methods check outcome serialization, error handling and absence of direct project imports in the oracle. Nine existing smoke-test methods remain as regression checks. Counts refer to unittest methods, not the number of input executions.

| Requirement | Evidence |
| --- | --- |
| Valid and invalid registration behavior, ASCII and type rules | `tests/test_contracts.py`, REGISTRATION |
| Volume and member discounts, cent rounding, invalid types and domains | `tests/test_contracts.py`, PRICING |
| Inclusive overlap, disjoint and nested intervals, Gregorian validity, reversed intervals | `tests/test_contracts.py`, INTERVALS |
| Structured oracle outputs and harness input checks | `tests/test_oracles.py` |
| Previous core behavior | `tests/smoke_core.py` |

Run from the repository root with `PYTHONPATH=src` and the project interpreter using `python -m unittest discover -s tests -p "test_*.py" -v`. Run the smoke checks separately with pattern `smoke_core.py`. No third-party dependency is necessary for this stage.

## Research validity

The fixtures are engineering checks, not the frozen example-based research catalog or main observations. Passing them is not proof of correctness or coverage completeness. Boundary-focused development checks, input preparation, mutant engine validation and pilot execution remain pending. No mutation scores or conclusions about relative strategy effectiveness are claimed.
