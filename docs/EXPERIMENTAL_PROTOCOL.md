# Experimental Protocol and Reproducibility Framework

## Project Information

- Project: TestQuality Lab
- Project ID: TQL-001
- Author: Amirhossein Goudarzi
- Research field: Empirical Software Engineering
- Date: 2026-12-14
- Document version: 1.0
- Status: Pre-pilot experimental protocol

## Abstract

This protocol defines a controlled empirical study
of structural code coverage, mutation detection,
and execution cost in Python software testing.

The study compares example-based, boundary-value,
and property-based input generation strategies
using a common benchmark and documented test oracles.

The experimental design emphasizes reproducibility,
transparent evaluation, and cautious interpretation
of empirical evidence.

## 1. Research Objectives

The experimental procedure addresses:

- RQ1: Coverage and mutation score relationships.
- RQ2: Differences between equally covered suites.
- RQ3: Testing strategy effectiveness and cost.

The research hypotheses and evaluation criteria
are specified in RESEARCH_HYPOTHESES.md.

## 2. Experimental Design

### 2.1 Benchmark Modules

Three deterministic Python modules will be developed:

- Input validation
- Pricing and discount calculation
- Date and interval logic

Each module will have a documented specification,
a defined input domain, and a designated test entry
point.

Monetary calculations will avoid unnecessary
floating-point ambiguity.

Date calculations will avoid dependencies on
the current system time.

### 2.2 Testing Strategies

Example-based testing:

Inputs will be selected from a predefined catalog
of conventional representative examples.

Boundary-value testing:

Inputs will be selected from a predefined catalog
emphasizing specification boundaries and adjacent
valid or invalid values.

Property-based testing:

Inputs will be generated using Hypothesis
strategies derived from the same input domain
and functional specification.

Generated input cases will be frozen before
mutation evaluation.

For the primary experiment, all three strategies
will use a common specification-derived oracle.

This design primarily isolates input selection
effects rather than comparing every aspect of
conventional and property-based testing.

Strategy-specific properties may be examined
separately as exploratory extensions.

### 2.3 Experimental Matrix

| Factor | Levels |
| --- | --- |
| Modules | 3 |
| Testing strategies | 3 |
| Input budgets | 10, 25, 50 |
| Seed blocks | 3 |

Planned baseline suite evaluations: 81.

The final design is subject to pilot validation.

### 2.4 Randomness and Input Budgets

Main experimental seeds:

- 101
- 202
- 303

Pilot seed:

- 991

Each strategy will produce a prepared sequence
of up to 50 input cases per module and seed.

The 10-case and 25-case suites will use prefixes
of the corresponding 50-case sequence.

Example and boundary catalogs will be frozen
before mutant evaluation. Seeded selection or
ordering will be documented.

Hypothesis generation will use explicit seeds,
generation-only phases, and no persistent
example database for the main input collection.

The actual generated cases will be saved because
a seed alone is not a complete reproducibility
guarantee across software versions.

Every executed test input will count toward the
budget, including duplicate cases.

The protocol targets one designated entry-point
invocation per prepared case.

Input-generation shortfalls will be reported
rather than silently filled with additional cases.

Nested budgets and shared seed blocks create
dependence between experimental observations.

The 81 evaluations are not independent samples.

## 3. Test Oracle Design

Expected behavior will be derived from the written
functional specification.

Expected outputs or acceptance conditions must not
be generated exclusively by the implementation
under test.

A shared oracle will be used across strategies
where possible.

Expected exceptions and invalid input behavior
will be explicitly documented.

The original software must pass all prepared
test cases before mutation analysis begins.

## 4. Mutation Testing Engine

### 4.1 Implementation

A lightweight first-order mutation engine will
be developed using Python's standard ast module.

The engine will apply one syntactic modification
at a time to the original source representation.

The implementation is a research prototype,
not a production-grade mutation testing system.

### 4.2 Mutation Operators

Candidate operator categories include:

- Relational boundary replacement
- Equality and inequality replacement
- Arithmetic operator replacement
- Boolean operator replacement
- Selected integer constant replacement

The exact replacement mappings will be documented
before the main experiment.

Operators will be restricted to supported
function-body locations.

Test code, oracle code, imports, and experimental
infrastructure will not be mutated.

### 4.3 Mutant Identification

Each mutant will receive a stable identifier
derived from:

- Module and source version
- Source location
- AST node or operator position
- Original operator
- Replacement operator

Mutant metadata and source fingerprints
will be recorded.

Duplicate or unchanged AST candidates will
be identified and excluded.

### 4.4 Mutant Population

A maximum of 30 eligible mutants per module
is proposed for the main experiment.

If more eligible mutants are available,
a deterministic sample will be selected from
a stable, sorted candidate manifest.

Sampling seed: 4242.

The sampling decision will be made before
evaluating the main test suites.

The same selected mutant population will
be used across all testing strategies.

A maximum of 2,430 main suite-mutant executions
is expected under the proposed design.

### 4.5 Mutation Validation

Each candidate must be syntactically valid
and compile successfully.

Engine validation will include:

- Known mutation operator examples
- Verification of single-edit behavior
- Known detectable mutations
- Known surviving mutations
- Invalid mutant classification
- Timeout handling
- Original source preservation

Equivalent mutants will only be excluded when
a documented justification establishes
equivalence within the specified input domain.

Unresolved possible equivalents will remain
in the analysis and be discussed as a limitation.

## 5. Execution Isolation

Mutated code will be evaluated in isolated
temporary working directories or subprocesses.

The original version-controlled source files
must remain unchanged.

Mutant execution will use the same frozen
input sequence and oracle as baseline execution.

Each mutation run will use a bounded timeout.

The preliminary timeout is five seconds per
suite-mutant execution, subject to pilot
validation on the development computer.

Mutation outcomes will be reproducible from
the recorded manifest and prepared inputs.

## 6. Mutation Outcome Classification

| Status | Meaning |
| --- | --- |
| KILLED | A specification-derived check detects incorrect behavior |
| SURVIVED | All applicable checks pass |
| INVALID | Mutant fails predefined construction or compilation checks |
| EQUIVALENT | Equivalence is established and documented |
| TIMEOUT | Execution exceeds the configured limit |
| ERROR | Experimental infrastructure fails |

Uncovered mutants that pass the suite will
be classified as surviving mutants.

Unexpected target exceptions will count as
detections only when they violate the
documented behavioral specification.

Harness and infrastructure exceptions must
be distinguished from target behavior.

Infrastructure errors will receive one
controlled retry. Persistent errors will
remain recorded.

## 7. Evaluation Metrics

### 7.1 Line Coverage

LC = covered_statements / total_statements * 100

### 7.2 Branch Coverage

BC = covered_branches / total_branches * 100

Coverage will be measured on the original
target module using Coverage.py.

Separate statement and branch counts will
be extracted from machine-readable reports.

Covered element identities will be preserved
where available.

Undefined denominators will be reported as
missing values rather than zero.

### 7.3 Mutation Score

MS = K / (K + S) * 100

K represents killed mutants.

S represents surviving mutants.

The primary comparison will use the common
evaluable mutant set within each module.

Mutants with unresolved timeout or infrastructure
error outcomes will be excluded consistently
across the compared suites.

All exclusions and denominator changes
must be reported.

Sensitivity analysis will examine the effect
of treating timeouts as killed or surviving,
using clearly documented denominators.

No mutation score will be reported for a
zero denominator.

### 7.4 Execution Cost

Baseline runtime will be measured separately
from coverage and mutation instrumentation.

A monotonic high-resolution timer will be used.

The prepared suite will receive one warm-up
execution and five measured executions.

The median measured duration will be the
primary runtime summary.

Input preparation time and total mutation
campaign time will be recorded separately.

Timing repetitions are technical measurements,
not independent test suites.

## 8. Experimental Execution Procedure

1. Freeze the functional specifications.
2. Validate the original software.
3. Freeze test input catalogs and strategies.
4. Generate and save prepared test inputs.
5. Verify actual input budgets.
6. Generate and validate candidate mutants.
7. Freeze the selected mutant population.
8. Execute baseline coverage measurements.
9. Execute baseline runtime measurements.
10. Evaluate the frozen suites against mutants.
11. Store raw outcomes and execution metadata.
12. Validate completeness and consistency.
13. Perform the predefined statistical analysis.

The execution order of suite conditions will
be deterministically randomized to reduce
systematic timing-order effects.

No experimental result may be silently
removed or replaced.

## 9. Data Management

The following logical datasets are proposed:

### suites.csv

- suite_id
- module
- strategy
- seed
- requested_budget
- actual_input_count
- unique_input_count
- input_preparation_ns
- source_commit

### coverage.csv

- suite_id
- covered_statements
- total_statements
- line_coverage
- covered_branches
- total_branches
- branch_coverage

### mutants.csv

- mutant_id
- module
- operator
- source_location
- source_fingerprint
- original_expression
- replacement_expression
- validation_status
- exclusion_reason

### mutation_results.csv

- suite_id
- mutant_id
- outcome
- duration_ns
- attempt
- diagnostic_message

### timing.csv

- suite_id
- repetition
- duration_ns

### inputs.jsonl

Prepared input cases, their order, suite
identifiers, and expected behavior.

### environment.json

Python version, operating system, hardware,
dependency versions, source commit, and
experiment configuration.

Raw data and derived analysis outputs will
be maintained separately.

## 10. Statistical Analysis Plan

RQ1 and H1:

- Module-level Spearman rank correlations
- Median of defined module coefficients
- Exploratory pooled comparisons

RQ2 and H2:

- Matched line and branch coverage counts
- Equal actual input budgets
- Common evaluable mutant populations
- Mutation score differences

RQ3 and H3:

- Matched strategy comparisons by module,
  budget, and seed block
- Condition-level median differences
- Median across module-budget conditions
- Runtime and mutation score trade-offs

The evaluation criteria defined in
RESEARCH_HYPOTHESES.md remain authoritative.

The study will emphasize descriptive
statistics and effect magnitudes.

No independence assumption will be made
for nested or repeated test suites.

## 11. Pilot Study

Before the main experiment, a limited pilot
will evaluate:

- Windows compatibility
- Dependency compatibility
- Mutation engine correctness
- Input generation completeness
- Test oracle correctness
- Timeout suitability
- Data export reliability
- Approximate experimental execution cost

The pilot will use one module, a 10-case
budget, a separate seed, and up to five mutants.

Pilot results will not be included in the
main experimental dataset.

Any changes to the experimental protocol
will be documented and committed before
the main evaluation.

## 12. Reproducibility Requirements

The final research artifact will include:

- Source code and functional specifications
- Versioned experimental protocol
- Test suites and prepared inputs
- Mutation operator definitions
- Mutant manifests
- Dependency versions
- Raw experimental outcomes
- Data validation scripts
- Statistical analysis scripts
- Research figures
- Execution instructions

All primary experiments will run locally
without requiring paid cloud services.

GitHub is the authoritative repository.

Google Drive stores versioned documentation
snapshots through the established
semi-automated export workflow.

## 13. Threats to Validity

Internal validity:

Oracle quality, input selection, operator
choice, and experimental infrastructure may
influence observed differences.

Construct validity:

Structural coverage and mutation score do
not fully represent software quality or
real-world fault detection.

External validity:

Three synthetic Python modules provide
limited generalizability.

Conclusion validity:

Shared mutants, nested budgets, repeated
observations, and a small benchmark restrict
statistical inference.

Equivalent mutants and the exclusion of
incomparable outcomes may affect estimates.

These limitations will be explicitly addressed
in the final research report.

## 14. Research Integrity

Experimental predictions must remain separate
from observed findings.

The research will preserve contradictory,
negative, and inconclusive outcomes.

No experimental data will be fabricated.

Methodological revisions will be traceable
through version control.

This study does not claim peer-reviewed
publication or institutional affiliation.

## 15. References and Technical Resources

Academic references:

See REFERENCES.md for P01-P04.

Technical documentation:

- Python 3.12 AST:
  https://docs.python.org/3.12/library/ast.html

- Coverage.py JSON reporting:
  https://coverage.readthedocs.io/en/latest/commands/cmd_json.html

- Hypothesis settings:
  https://hypothesis.readthedocs.io/en/latest/settings.html

## 16. Current Status

The research design has been documented.

Implementation and pilot validation remain pending.

No main experimental data have been collected.
No empirical findings have been established.
