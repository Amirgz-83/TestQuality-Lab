# Research Questions

Author: Amirhossein Goudarzi

## Project Information

- Project: TestQuality Lab
- Project ID: TQL-001
- Date: 2026-12-14
- Document version: 1.0
- Status: Defined before experimental evaluation

## 1. Purpose

This document defines the research questions,
operational measurements, and planned evaluation
criteria for the empirical study.

The questions are established before collecting
experimental results.

## 2. RQ1 - Coverage and Mutation Detection

What is the relationship between structural code
coverage and mutation detection effectiveness?

### Motivation

Structural coverage measures execution of code
elements but does not directly measure whether
incorrect behavior is detected.

### Measurements

- Line coverage
- Branch coverage
- Mutation score

### Analysis

- Spearman rank correlation
- Scatter plots
- Module-level comparisons
- Exploratory input-budget comparisons

Pooled correlations will be interpreted cautiously
because observations share modules, mutants,
and experimental conditions.

No independent-sample assumption will be made
for repeated evaluations.

## 3. RQ2 - Coverage Limitations

Can test suites with equivalent or similar
structural coverage exhibit different mutation
detection capabilities?

### Motivation

Test suites may execute similar code structures
while differing in their ability to detect
incorrect software behavior.

### Evaluation Criteria

The primary analysis will compare suites with
identical line and branch coverage counts within
the same software module and input-budget level.

A secondary exploratory analysis will consider
suites differing by no more than five percentage
points in both coverage measures.

### Measurements

- Line coverage difference
- Branch coverage difference
- Mutation score difference

### Analysis

- Matched comparisons
- Absolute mutation score differences
- Comparative visualizations
- Reporting of the number of eligible comparisons

If insufficient matched observations exist,
this limitation will be reported explicitly.

## 4. RQ3 - Testing Strategy Efficiency

How do example-based, boundary-value, and
property-based testing compare under controlled
input budgets and measured execution costs?

### Experimental Factors

Testing strategies:

- Example-based testing
- Boundary-value testing
- Property-based testing

Preliminary input budgets:

- 10 executed input cases
- 25 executed input cases
- 50 executed input cases

### Measurements

- Mutation score
- Executed input count
- Baseline execution time
- Test function count
- Number of detected mutants

### Analysis

- Comparisons within each module and input budget
- Descriptive statistics
- Paired differences where appropriate
- Effectiveness and execution-cost comparisons

Actual input counts will be recorded.

Comparisons with unequal executed input counts
will be identified separately.

## 5. Operational Definitions

### 5.1 Line Coverage

The percentage of executable source statements
reported as executed by the coverage tool.

Coverage will be restricted to the target module.

### 5.2 Branch Coverage

The percentage of measurable branch destinations
executed during test evaluation.

Branch coverage will be calculated using explicit
branch counts rather than a combined coverage
summary.

### 5.3 Mutation Score

MS = K / (K + S) * 100

Where:

- K: Number of eligible mutants killed.
- S: Number of eligible mutants surviving,
  including uncovered mutants.

Invalid mutants, confirmed equivalent mutants,
timeouts, and infrastructure failures will be
reported separately.

A score will not be calculated when K + S is zero.

Timeout handling and sensitivity analysis will
be specified in the experimental protocol.

### 5.4 Input Budget

The number of executed input cases evaluated
against the target software module.

Input counts will not be inferred solely from
the number of test functions.

Duplicate executed cases will count toward the
execution budget and will be reported.

### 5.5 Execution Cost

Elapsed time required to execute a prepared
test suite against the original software.

Input preparation and mutation campaign costs
will be measured separately where applicable.

Repeated timing measurements will not be treated
as independent experimental test suites.

### 5.6 Test Oracle

A mechanism used to determine whether observed
software behavior satisfies its specification.

Where practical, common specifications and shared
oracle mechanisms will be used across strategies
to reduce uncontrolled differences.

Any strategy-specific assertions or properties
will be documented.

### 5.7 Coverage Similarity

Primary criterion:

Identical line and branch coverage counts within
the same module.

Secondary criterion:

Absolute differences of no more than five
percentage points in both coverage measures.

The secondary threshold is a predefined
operational choice for this study, not a
universal software testing standard.

## 6. Experimental Controls

The study will control or record:

- Source code version
- Software module
- Input budget
- Mutation operator configuration
- Common eligible mutant population
- Python version
- Dependency versions
- Random seeds
- Hardware environment
- Test oracle design

Generated inputs will be recorded before mutation
evaluation to prevent adaptive changes caused by
mutant-specific behavior.

## 7. Research Question Traceability

| Question | Primary metrics | Planned analysis |
| --- | --- | --- |
| RQ1 | Line coverage, branch coverage, mutation score | Spearman correlation |
| RQ2 | Coverage differences, mutation score differences | Matched comparisons |
| RQ3 | Mutation score, input count, runtime | Strategy comparison |

## 8. Interpretation Constraints

- Mutation detection is not equivalent to
  real-world fault detection.
- Coverage is not a complete measure of quality.
- Repeated evaluations may be statistically
  dependent.
- The small benchmark limits generalizability.
- Exploratory findings will be identified.
- Missing or inconclusive results will be reported.

## 9. Research Integrity

Research questions are documented before
experimental data collection.

Any subsequent methodological changes must
be recorded with their rationale and date.

No experimental conclusions have been established.

## 10. Related Documents

- RESEARCH_PROPOSAL.md
- LITERATURE_REVIEW.md
- REFERENCES.md
