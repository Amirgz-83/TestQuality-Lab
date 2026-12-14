# Software Architecture and Functional Specifications

- Project: TestQuality Lab (TQL-001)
- Project owner: Amirhossein Goudarzi
- Date: 2026-12-14
- Document version: 1.0
- Design baseline: v0.2.0 (3ed7dd9)
- Status: Proposed architecture; implementation and pilot validation pending

## 1. Architectural objective

Use a small, deterministic, dependency-light Python benchmark that runs locally on Windows with Python 3.12.2. Separate the system under test, independent specification-derived oracles, input preparation, measurement and analysis. No network, database, GUI or GPU is needed for experiments. The benchmark is deliberately synthetic; external validity is limited.

## 2. Planned repository layout

```text
src/testquality_lab/
    __init__.py
    benchmark/
        __init__.py
        validator.py
        pricing.py
        intervals.py
    oracles.py
    inputs.py
    mutation.py
    runner.py
    metrics.py
tests/
    test_validator.py
    test_pricing.py
    test_intervals.py
    test_oracles.py
    test_inputs.py
    test_mutation.py
    test_runner.py
experiments/
    config.json
    run_pilot.py
    run_main.py
    analyze.py
data/
    pilot/
    main/
results/
figures/
docs/
scripts/
.github/workflows/
pyproject.toml
```

Names are proposed; files will be created in subsequent tasks, not in this design-only milestone. Source package uses the src layout and will be installed into the existing virtual environment. Dependencies and their versions will be recorded after compatibility testing.

## 3. Component responsibilities and interfaces

| Component | Responsibility | Boundary |
| --- | --- | --- |
| benchmark | Pure business-logic functions | Standard library only; no experiment imports |
| oracles | Specification-derived expected behavior | Must not call benchmark functions or reuse their decision logic wholesale |
| inputs | Prepare, label and freeze inputs | No mutant outcomes or adaptive post-freeze selection |
| mutation | Enumerate, identify and materialize single AST edits | Mutates only benchmark source; does not modify tracked files |
| runner | Evaluate frozen inputs against original or isolated mutant | Structured outcomes and bounded subprocess timeout |
| metrics | Coverage extraction, timing, score calculation | No input selection or source mutation |
| experiments | Configuration and orchestration | Write pilot and main outputs separately |
| analysis | Descriptive evaluation of recorded outcomes | No modification of raw data |

Dependency direction: experiment orchestration -> inputs/oracles, benchmark, mutation, runner and metrics -> recorded data -> analysis. The benchmark does not depend on its tests or research harness.

## 4. Functional contracts

Each module has one public entry point. Cases use JSON-compatible positional arguments and expected outcomes. Type rules and exact boundaries are defined here before implementation; these are study design choices, not industry standards. An input case invokes the designated entry point once. For integer arguments, bool is not an integer for contract purposes. Type violations raise TypeError unless otherwise specified. Benchmark functions are deterministic and side-effect free.

### M1 - Input validator

`validate_registration(age: int, username: str, password: str) -> bool`

For correctly typed inputs, return True exactly when all conditions hold: 18 <= age <= 65; username has 3 to 16 characters inclusive, all ASCII letters, digits or underscore, and starts with an ASCII letter; password has 8 to 32 characters inclusive, all printable ASCII characters (code points 32 to 126), and contains at least one ASCII letter and one ASCII digit. Return False for correctly typed inputs that violate any condition. Wrong argument types raise TypeError. No normalization, trimming, Unicode case-folding, credential storage or external validation. Synthetic data only; this is not a production authentication policy.

Examples: (18, "abc", "pass1234") -> True; (17, "abc", "pass1234") -> False; (65, "A_1", "abcdefg1") -> True; (66, "A_1", "abcdefg1") -> False; (18, "1ab", "pass1234") -> False; (18, "abc", "password") -> False.

### M2 - Pricing engine

`calculate_total(unit_price_cents: int, quantity: int, member: bool) -> int`

Accept price 0..100000 cents and quantity 1..100 inclusive. Wrong types raise TypeError; out-of-range integers raise ValueError. Gross = price * quantity. Volume discount is 0% for quantity 1..4, 5% for 5..9 and 10% for 10..100. Members receive an additional 5 percentage points. Return gross * (100 - total_discount_percent) // 100, i.e., round down the final payable amount to a whole cent. No tax, shipping, floating-point operations or external services. Member must be a bool.

Examples: (100, 4, False) -> 400; (100, 5, False) -> 475; (100, 10, True) -> 850; (101, 1, True) -> 95; (0, 1, False) -> 0; quantity 0 raises ValueError.

### M3 - Date and interval logic

`overlap_days(start_a: str, end_a: str, start_b: str, end_b: str) -> int`

Accept exact ASCII YYYY-MM-DD Gregorian date strings within 2000-01-01..2099-12-31 inclusive. Incorrect types raise TypeError. Malformed, impossible, out-of-domain or reversed intervals raise ValueError. Intervals are inclusive at both endpoints. Return the number of calendar dates shared by the two intervals, or zero for disjoint intervals. Single-day intervals are valid. No clock, timezone or locale dependency. Use standard-library date parsing and arithmetic after strict format checking.

Examples: [2024-02-28, 2024-03-01] intersect [2024-02-29, 2024-03-02] -> 2; two intervals sharing only an endpoint -> 1; disjoint intervals -> 0; 2023-02-29 raises ValueError.

## 5. Oracle and test design

Use independently expressed rules and expected exception types; verify oracles against hand-calculated examples and boundary cases before freezing inputs. The main study uses shared oracles with conventional catalogs, boundary-focused catalogs and Hypothesis-generated inputs. This isolates input selection, not the complete practice of property-based testing. Any strategy-specific metamorphic checks belong to a separately labeled exploratory extension. Generate 50-case sequences, retain 10/25 prefixes and log duplicates and actual execution counts. The main input domains and sampling distributions will be specified before the pilot and frozen before the main campaign. Avoid deriving expected values by executing the implementation under test.

## 6. Mutation and execution design

Apply a single supported AST edit to a function-body location, using a deterministic candidate ordering and stable IDs that include a source fingerprint. Restrict edits to the benchmark package. Compile each candidate; exclude unchanged and duplicate ASTs and documented equivalent mutants. Proposed cap: 30 eligible mutants per module, sampled with seed 4242 if needed. Keep original files unchanged. Execute candidates in a separate process with a bounded timeout and explicit result protocol; distinguish target exceptions from harness failures. The worker receives the frozen input cases and expected outcomes, not a mutable strategy generator. Coverage is measured only on the original benchmark source. Timing is performed without coverage instrumentation. Follow EXPERIMENTAL_PROTOCOL.md for scoring and exclusions.

## 7. Engineering acceptance criteria

Before implementation can be considered validated:

- All three functional contracts are implemented and pass hand-calculated examples, boundary cases and type/exception tests.
- Oracle checks are independently validated; baseline suites pass on the original source.
- Mutation-engine tests demonstrate single-edit behavior, deterministic IDs, known killed/surviving mutants, invalid candidates, timeout classification and original-source preservation.
- Frozen inputs, coverage counts, timing and mutation outcomes are serialized with stable IDs and schema validation.
- A separate pilot using seed 991, 10 cases and up to five mutants runs locally; its results are not mixed with main data.
- Any change to contracts, operator mappings, input generation or experimental criteria is documented before the main experiment.

## 8. Reproducibility and scope

Record Python/dependency versions, configuration, source commit, input sequences, mutant manifest, execution order and raw outcomes. The proposed 81 conditions remain dependent through shared seeds and nested budgets. No inference of real-fault detection or general superiority is justified without additional evidence. The custom engine is a limited research prototype, not an industrial mutation-testing implementation.

Related documents: RESEARCH_PROPOSAL.md, RESEARCH_QUESTIONS.md, RESEARCH_HYPOTHESES.md, EXPERIMENTAL_PROTOCOL.md and RESEARCH_DESIGN_BRIEF.md.
