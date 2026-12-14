# Research Hypotheses

Author: Amirhossein Goudarzi

## Project Information

- Project: TestQuality Lab
- Project ID: TQL-001
- Date: 2026-12-14
- Document version: 1.0
- Status: Defined before experimental evaluation

## 1. Purpose

This document establishes directional research
hypotheses and predefined evaluation criteria
before experimental data collection.

The hypotheses are motivated by the research
questions and preliminary literature review.

They are predictions, not established findings.

## 2. H1 - Coverage and Mutation Detection

### Related Research Question

RQ1

### Research Hypothesis

Higher structural code coverage is generally
associated with higher mutation detection
effectiveness within the selected benchmark.

### Evaluation Metrics

- Line coverage
- Branch coverage
- Mutation score
- Spearman rank correlation coefficient

### Primary Evaluation

Calculate Spearman correlations between branch
coverage and mutation score separately for
each software module.

Report the individual coefficients and their
median across modules.

The descriptive prediction is supported when
the median coefficient is positive and at least
two module-level coefficients are defined.

Undefined correlations must be reported.

If fewer than two module-level coefficients
are defined, the evaluation is inconclusive.

### Secondary Evaluation

- Line coverage correlations
- Pooled exploratory correlations
- Comparisons within input-budget levels
- Scatter plots and outlier inspection

### Interpretation

A positive association does not establish
causality or demonstrate that coverage alone
is sufficient to evaluate test effectiveness.

Input-budget differences may influence
the observed association.

## 3. H2 - Coverage Limitations

### Related Research Question

RQ2

### Research Hypothesis

Test suites with identical structural coverage
and equal executed input counts can exhibit
different mutation detection effectiveness.

### Primary Evaluation Criteria

Compare test suites across strategies with:

- The same software module
- The same input-budget level
- Equal actual executed input counts
- Identical covered line counts
- Identical covered branch counts
- A common evaluable mutant population

Calculate the absolute difference between
their mutation scores.

### Practical Threshold

A difference of at least ten percentage points
is defined as a practically relevant difference
for this study.

The descriptive prediction is supported if at
least one eligible comparison reaches this
threshold.

Report all eligible comparisons, not only
those supporting the prediction.

If no eligible comparisons exist, the
evaluation is inconclusive.

### Secondary Evaluation

Explore comparisons with coverage differences
of no more than five percentage points in
both line and branch coverage.

### Interpretation

Identical coverage counts do not necessarily
indicate execution of identical code elements.

Where available, coverage element identities
will also be inspected.

The existence of a qualifying pair does not
establish how frequently such differences
occur in other software systems.

## 4. H3 - Property-Based Testing Effectiveness

### Related Research Question

RQ3

### Research Hypothesis

Property-based testing achieves higher mutation
detection effectiveness than conventional
example-based testing under comparable input
budgets within the selected benchmark.

### Experimental Comparison

Primary strategies:

- Property-based testing
- Conventional example-based testing

Input-budget levels:

- 10 executed input cases
- 25 executed input cases
- 50 executed input cases

Comparisons must use the same target module,
equal actual input counts, and a common
evaluable mutant population.

### Primary Effect Measure

Delta_MS = MS_property - MS_example

All mutation score differences are expressed
in percentage points.

For each module and input-budget condition,
summarize repeated evaluations using the
median mutation score difference.

Summarize the resulting module-budget
condition differences using their median.

### Practical Threshold

A median improvement of at least five
percentage points is defined as the
practical support criterion.

The target design contains nine module-budget
conditions.

If the planned conditions cannot be evaluated
comparably, report the available differences
and classify the primary evaluation as
inconclusive.

Any revised design must be documented before
the main experimental evaluation.

### Secondary Evaluation

- Boundary-value testing comparisons
- Executed test-case counts
- Baseline execution time
- Input preparation time
- Mutation campaign execution time
- Mutation detection and runtime trade-offs

### Interpretation

A higher mutation score does not automatically
imply lower execution cost or better detection
of real software faults.

## 5. Experimental Comparison Rules

- Use a consistent mutant population.
- Record actual executed input counts.
- Document random seeds where applicable.
- Separate invalid mutants from survivors.
- Report timeouts and infrastructure failures.
- Exclude confirmed equivalent mutants.
- Use common evaluable mutant sets for
  direct strategy comparisons.
- Report excluded mutants and resulting
  denominator changes.
- Do not treat repeated deterministic
  evaluations as independent observations.

Timeout handling and sensitivity analysis
will be finalized in the experimental protocol.

## 6. Evaluation Outcomes

Each primary prediction will receive one
of the following descriptive classifications.

### Supported

The predefined evaluation criterion is met.

### Not Supported

The required comparison is available, but
the predefined criterion is not met.

### Inconclusive

The required evidence is insufficient,
undefined, or not comparable.

These classifications do not constitute
formal statistical hypothesis tests.

## 7. Statistical Interpretation

The benchmark contains a small number of
software modules and potentially dependent
experimental observations.

The primary evaluation is descriptive
and exploratory.

The study will not interpret the planned
81 baseline evaluations as 81 independent
statistical samples.

Formal significance testing will not be used
to make confirmatory claims unless justified
by the final experimental design.

## 8. Threshold Rationale

The five and ten percentage-point thresholds
are predefined operational choices intended
to distinguish practically relevant differences
within this benchmark.

They are not universal standards or
literature-derived minimum effect sizes.

Exact observed differences will be reported
regardless of threshold classification.

## 9. Research Integrity

All valid experimental outcomes will be
reported regardless of whether they support
the predefined predictions.

Methodological changes must include a date,
rationale, and an explanation of whether they
occurred before or after data collection.

Pilot-driven revisions must be distinguished
from post-hoc analytical changes.

Unexpected outcomes must not be removed
solely because they contradict expectations.

## 10. Research Traceability

| Hypothesis | Research question | Primary evaluation |
| --- | --- | --- |
| H1 | RQ1 | Module-level Spearman correlation |
| H2 | RQ2 | Matched coverage comparisons |
| H3 | RQ3 | Mutation score differences |

## 11. Related Documents

- LITERATURE_REVIEW.md
- REFERENCES.md
- RESEARCH_PROPOSAL.md
- RESEARCH_QUESTIONS.md

## 12. Current Status

The research hypotheses are defined.

The experimental protocol is pending.

No experimental data have been collected.
No research conclusions have been established.
