# Boundary-Value Testing and Reproducible Input Catalogs

- Project: TestQuality Lab (TQL-001)
- Project owner: Amirhossein Goudarzi
- Date: 2026-12-14
- Document version: 1.0
- Design baseline: v0.2.0 (3ed7dd9)
- Implementation baseline: 66b918e
- Status: Implementation and development verification; main experiment pending

## 1. Purpose

This component operationalizes the conventional example-based and boundary-value input selection strategies in the pre-pilot experimental protocol. Both strategies use the same specification-derived oracle (`oracles.expected_outcome`) and the same benchmark entry points. The comparison primarily concerns input selection rather than differences in assertion design. No mutation outcomes were used to select cases.

## 2. Specification traceability

| Module | Boundary families | Expected behavior |
| --- | --- | --- |
| Validator | Ages 17/18/19 and 64/65/66; username lengths 2/3/4 and 15/16/17; password lengths 7/8/9 and 31/32/33; ASCII character ranges | Validity boolean or TypeError for invalid argument types |
| Pricing | Price 0 and 100000 cents; quantity 1 and 100; discount thresholds 5 and 10; adjacent values; exact rounding | Whole-cent total rounded down, ValueError for out-of-domain values, or TypeError for invalid types |
| Intervals | Endpoint contact, adjacent disjoint intervals, single-day intervals, leap days, month/year transitions, domain endpoints and reversed intervals | Inclusive intersection size, ValueError for invalid dates/ranges, or TypeError for invalid types |

The contracts are defined in SOFTWARE_ARCHITECTURE.md. The credential-like values are synthetic and are not a production authentication policy.

## 3. Catalog construction

The conventional catalog contains representative interior cases, several ordinary invalid cases, and common overlap scenarios. The boundary catalog concentrates on exact cutpoints and nearby values, using a mixture of valid and invalid cases. Catalog entries are predetermined by explicit lists and deterministic combinations, not by execution feedback. Some cases can occur in both strategies; the strategies are not required to be disjoint.

| Module | Example catalog | Boundary catalog |
| --- | ---: | ---: |
| Validator | 62 | 71 |
| Pricing | 66 | 71 |
| Intervals | 66 | 72 |
| Total (counting entries in each catalog) | 194 | 214 |

All counts refer to unique JSON-encoded argument lists within each catalog after deduplication. Cases with different types (e.g., bool and int) retain their distinct representations. The table does not claim 408 globally distinct inputs across the two strategies.

## 4. Preparation and reproducibility

`input_catalog(module, strategy)` returns a fresh ordered list of argument lists. `prepare_cases(module, strategy, seed, budget)` uses a local `random.Random(seed)` instance to shuffle the catalog, then samples without replacement. Budgets 10 and 25 are prefixes of the 50-case sequence for the same module, strategy and seed. The main seeds remain 101, 202 and 303; seed 991 is reserved for the pilot. Each prepared record contains `args` (JSON-compatible positional arguments) and `expected` (return value or exception type from the shared oracle). One record corresponds to one planned target entry-point invocation. Duplicates are absent within these two catalog-based suites, but may occur in future strategies and across nested suites. The experiment harness will persist actual generated cases, ordering, seed, module, strategy, budget and source revision before mutant evaluation.

The catalogs implement 54 of the 81 planned baseline suite conditions (three modules, two strategies, three budgets, three seeds); this is a design count, not a claim that the main experiment has run. Property-based generation and its domain/distribution definitions will be added in TASK-015 before pilot evaluation.

## 5. Engineering verification

`tests/test_boundary.py` contains 54 hand-specified fixtures (22 registration, 19 pricing, 13 interval). Each is checked against both target and reference implementations, using exact expected types/values or exception classes. These are development checks, not additional experimental inputs.

`tests/test_inputs.py` verifies catalog capacity and uniqueness, target/oracle agreement for all 408 catalog entries, reproducibility, prefix nesting, parameter validation, JSON round-trip and isolation of fresh catalogs. Agreement is a consistency check and cannot establish oracle correctness on its own. The earlier independent fixtures and new boundary fixtures provide complementary evidence.

Verification of the delivered package against TASK-012 and TASK-013 source archives in Linux with Python 3.13.5: 25 discovered test methods (10 new and 15 existing) plus nine smoke test methods passed. Windows/Python 3.12.2 verification is required before marking this task complete on the project machine.

## 6. Limitations and research integrity

The catalogs have different valid/invalid input mixes, combination patterns and sizes. Equal execution budgets control the number of input cases, not input difficulty or distribution. These differences are part of the operational strategy definitions and may also limit interpretation. Report input composition and unique counts with results; avoid claiming universal strategy superiority. No main mutation scores or coverage results are available. Any pilot-driven catalog change must be versioned before the main campaign. These developer tests must not be added to the measured experimental suites.

Related documents: SOFTWARE_ARCHITECTURE.md, UNIT_TESTING_AND_ORACLES.md, EXPERIMENTAL_PROTOCOL.md, RESEARCH_HYPOTHESES.md.
