# Research Proposal

Author: Amirhossein Goudarzi

## Project Information

- Project: TestQuality Lab
- Project ID: TQL-001
- Date: 2026-12-14
- Document version: 1.0
- Status: Proposed research design

## 1. Research Title

An Empirical Evaluation of Software Test Quality
Using Code Coverage and Mutation Testing

## 2. Abstract

Software testing is a fundamental component of
software quality assurance. Structural code coverage
is commonly used to evaluate test suites, but high
coverage does not necessarily imply strong fault
detection capability.

This project proposes a controlled empirical study
comparing example-based, boundary-value, and
property-based testing strategies in Python.

The study will measure structural coverage, mutation
detection effectiveness, and execution cost under
documented experimental conditions.

The expected outcome is a reproducible experimental
package and a transparent analysis of the strengths
and limitations of the selected testing strategies.

## 3. Problem Statement

Code coverage measures the execution of software
structures but does not directly measure the ability
of assertions to detect incorrect behavior.

Mutation testing provides complementary evidence
by introducing controlled changes to source code
and evaluating whether test suites detect them.

An experimental comparison is required to investigate
how these measures relate under different testing
strategies and execution budgets.

## 4. Research Motivation

Previous studies have identified limitations in
interpreting coverage and mutation scores as direct
indicators of fault detection effectiveness [P01-P03].

Recent research has also demonstrated the potential
benefits of property-based testing in Python [P04].

This project investigates these relationships within
a small, transparent, and reproducible benchmark.

## 5. Research Aim

To evaluate the relationship between structural code
coverage, mutation detection effectiveness, and
execution cost across selected Python testing
strategies.

## 6. Research Objectives

- O1: Develop a controlled Python software benchmark.
- O2: Implement three testing strategies.
- O3: Measure line and branch coverage.
- O4: Evaluate mutation detection effectiveness.
- O5: Record and compare test execution costs.
- O6: Analyze relationships between evaluation metrics.
- O7: Produce a reproducible research artifact.

## 7. Preliminary Research Questions

RQ1:
What is the relationship between structural code
coverage and mutation score?

RQ2:
Can test suites with similar structural coverage
exhibit different mutation detection capabilities?

RQ3:
How do testing strategies compare in mutation
detection effectiveness under controlled input
budgets and measured execution costs?

## 8. Research Methodology

The study will use a quantitative, controlled
experimental design.

### 8.1 Software Benchmark

Three deterministic Python modules are proposed:

- Input validation
- Pricing and discount calculation
- Date and interval logic

All modules will have documented functional
requirements.

### 8.2 Testing Strategies

- Conventional example-based testing
- Boundary-value testing
- Property-based testing

The strategies will be operationally defined
to minimize overlap and ambiguity.

### 8.3 Experimental Design

The preliminary experimental matrix includes:

- Three software modules
- Three testing strategies
- Three input-budget levels: 10, 25, and 50
- Three repetitions per experimental condition

This produces a target of 81 baseline test-suite
evaluations, subject to pilot testing.

Mutation analysis will require additional executions.

Input budgets will be defined using actual executed
test cases rather than test function counts alone.

Deterministic repetitions will not be interpreted
as independent statistical observations.

### 8.4 Independent Variables

- Testing strategy
- Software module
- Input-budget level

### 8.5 Dependent Variables

- Line coverage percentage
- Branch coverage percentage
- Mutation score
- Number of detected mutants
- Executed test-case count
- Test execution time

### 8.6 Control Variables

- Source code version
- Functional requirements
- Mutant population
- Hardware and operating environment
- Python and dependency versions
- Mutation operators
- Input-budget definitions

Random seeds and actual execution counts will
be recorded where applicable.

### 8.7 Mutation Analysis

The same eligible mutant population will be used
when comparing strategies on a given module.

Invalid mutants, known equivalent mutants,
timeouts, and infrastructure errors will be
reported separately according to a predefined
classification protocol.

Mutation scores will not be interpreted as direct
measurements of real-world fault detection.

### 8.8 Statistical Analysis

The proposed analysis includes:

- Descriptive statistics
- Spearman rank correlation
- Comparative visualizations
- Paired comparisons where appropriate
- Effect-size reporting

Dependence between repeated observations and
the small benchmark size will be considered.

Confirmatory statistical claims will be avoided
unless justified by the final experimental design.

## 9. Research Tools

- Python
- Pytest
- Coverage.py
- Hypothesis
- A compatible mutation testing implementation
- Pandas
- SciPy
- Matplotlib
- Git and GitHub

The mutation testing implementation will be
selected after a local compatibility pilot.

All experiments are intended to run locally.

## 10. Expected Contributions

- A documented Python testing benchmark.
- A reproducible experimental methodology.
- A common mutation evaluation pipeline.
- Structured experimental datasets.
- Comparative statistical analysis.
- An English research report.
- A version-controlled replication package.

These contributions are expected deliverables,
not established research findings.

## 11. Scope and Delimitations

The project is limited to three small Python
modules and selected testing strategies.

The study does not attempt to establish universal
relationships across programming languages,
industrial systems, or real software defects.

It does not claim to be the first investigation
of coverage, mutation testing, or property-based
testing.

## 12. Threats to Validity

### Internal Validity

Differences in test oracles, input budgets,
randomness, and implementation choices may
influence the observed results.

### Construct Validity

Coverage and mutation scores capture different
aspects of testing effectiveness.

Neither metric fully represents software quality.

### External Validity

Results from small synthetic modules may not
generalize to industrial software systems.

### Conclusion Validity

A limited benchmark and dependent observations
may restrict the strength of statistical inference.

## 13. Reproducibility

The repository will preserve:

- Experimental protocol
- Source code
- Test suites
- Dependency versions
- Mutation configurations
- Random seeds
- Raw experimental data
- Analysis scripts
- Research figures
- Version history

GitHub serves as the primary repository.

Google Drive stores versioned documentation
snapshots through a semi-automated export workflow.

## 14. Research Ethics and Integrity

The study will use synthetic software inputs
and will not collect personal or confidential data.

Experimental outcomes will be reported regardless
of whether they support the research hypotheses.

Failed runs, exclusions, and methodological
changes will be documented.

## 15. Research Schedule

- Phase 0: Initialization - completed
- Phase 1: Research design
- Phase 2: Implementation
- Phase 3: Experimental evaluation
- Phase 4: Statistical analysis
- Phase 5: Final research documentation

Target duration: four weeks in total,
subject to pilot results and implementation effort.

## 16. References

The primary academic references P01-P04 are
documented in REFERENCES.md.

## 17. Current Research Status

This document describes a proposed study.

No experiments have been conducted.
No empirical findings have been established.
