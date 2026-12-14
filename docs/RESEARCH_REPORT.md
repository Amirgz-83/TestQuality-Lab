# TestQuality Lab: An Empirical Evaluation of Software Test Quality Using Code Coverage and Mutation Testing

Amirhossein Goudarzi — TQL-001 · 14 December 2026

Independent research portfolio manuscript · Draft for author review · Evidence milestone v0.5.0

## Abstract

Structural code coverage indicates which program elements have been exercised, but does not directly establish whether a test suite detects incorrect behavior. This study compares example-based, boundary-value and Hypothesis-based input selection on three deterministic Python benchmark modules using a common specification-derived oracle. The completed main campaign comprises 81 suites, 65 first-order abstract syntax tree (AST) mutants and 1,755 suite-mutant pairs. Mean suite mutation scores are 33.80%, 79.99% and 64.80%, respectively. The median module-level Spearman correlation between branch coverage and mutation score is 0.677. Forty of 45 eligible cross-strategy pairs with equal line and branch coverage counts differ by at least ten percentage points in mutation score. The median matched condition-level property-minus-example contrast is +24 percentage points. All three predefined descriptive criteria are met. The results indicate that coverage and mutation score offer complementary evidence within this benchmark; they do not establish causality, significance or general effectiveness on production software. Frozen inputs, raw outcomes, fingerprints and executable analysis support review and reproduction.

**Keywords:** empirical software engineering; mutation testing; structural coverage; property-based testing; reproducibility.

## 1. Introduction and related work

Coverage is comparatively inexpensive to collect, but execution of a line or branch does not guarantee that an input exposes a behavioral difference. Mutation testing introduces controlled syntactic changes and evaluates whether tests distinguish the altered behavior from the expected behavior. The project asks how these measures relate when the input budget and oracle are controlled. Its contribution is a small reproducible comparison, not a novel mutation algorithm or a representative industrial benchmark.

A targeted, non-systematic literature review informed the design. Inozemtseva and Holmes [1] reported limited coverage-effectiveness associations after controlling for suite size in Java systems. Just et al. [2] found evidence relating mutant detection to real fault detection. Papadakis et al. [3] reported weaker correlations when suite size is controlled, while finding mutation-guided improvement useful. Ravi and Coblenz [4] studied Python property-based tests and reported mutation-detection benefits. Their results motivate the comparison but are not assumed to transfer quantitatively to these synthetic modules. This study isolates input selection with a common oracle rather than comparing every feature of test frameworks.

## 2. Research questions and predefined criteria

| Question | Descriptive criterion |
| --- | --- |
| RQ1/H1: coverage and effectiveness | Positive median module-level branch-coverage Spearman coefficient, with at least two defined coefficients. |
| RQ2/H2: limitations of coverage | At least one eligible equal-coverage cross-strategy comparison differs by 10 percentage points or more in mutation score. |
| RQ3/H3: strategy and cost | Median matched property-minus-example condition contrast is at least +5 percentage points. Runtime and preparation are reported separately. |

These operational thresholds were specified in the project hypothesis document before the main campaign. They are practical descriptive rules, not tests of population-level statistical significance. The full definitions are in [RESEARCH_HYPOTHESES.md](RESEARCH_HYPOTHESES.md) and [EXPERIMENTAL_PROTOCOL.md](EXPERIMENTAL_PROTOCOL.md).

## 3. Experimental methodology and implementation

The benchmark consists of deterministic, dependency-free target functions. A registration validator applies inclusive age and ASCII string constraints; pricing computes integer-cent totals with membership and quantity discounts; intervals computes inclusive Gregorian date overlap. Each has an independently expressed specification-derived oracle that compares typed returns or exceptions. The oracle is shared across all input-selection strategies.

| Factor | Levels |
| --- | --- |
| Modules (selected mutants) | validator (25), pricing (27), intervals (13) |
| Input selection | Example, Boundary, Property |
| Seeds | 101, 202, 303 |
| Nested input budgets | 10, 25, 50 |
| Main design | 3 × 3 × 3 × 3 = 81 suites |

Example and boundary inputs are drawn from separate predefined catalogs. The boundary catalogs intentionally reflect knowledge of the functional contracts. Hypothesis 6.135.20 generates 50 structured tuples per module/seed, using generation only, with the example database and deadline disabled; smaller budgets are prefixes. All strategies use nested budgets and count repeated inputs toward the budget. Nine interval property suites contain repeated occurrences. Input distributions and complexity are not necessarily matched.

The AST engine creates first-order mutants in top-level function bodies using boundary, equality, arithmetic, Boolean and integer-constant edits. Structural deduplication, compilation and stable source-derived IDs are checked. Selection uses seed 4242 with a cap of 30 eligible mutants per module; all 65 selected mutants are shared across the relevant 27 suites. Equivalent mutants are not assumed to be identifiable merely because they survive. The runner compares each frozen case against its reference outcome in a separate subprocess per suite-mutant pair, with a five-second timeout and a single retry for infrastructure errors only. This is isolation, not a security sandbox.

The pilot (validator only, seed 991, five mutants, three suites, 15 pairs) checked feasibility and remains separate. Main preparation, baseline and mutation execution orders are reproducibly shuffled with seed 4242. Frozen inputs and candidate identities are recorded before measurement. The baseline must pass before mutant execution. Coverage.py 7.13.3 records original-module line and branch counts and identities, including module loading. Uninstrumented suite timing excludes loading and oracle computation; one warm-up and five timed repetitions yield a suite median. Input preparation time is recorded separately.

## 4. Data integrity and analysis

The main study ran on Windows 10 with Python 3.12.2, Intel Core i5-9400F (six logical CPUs), and approximately 16 GiB RAM. The mutation campaign took 93.802 seconds, excluding preparation and baseline measurement. The evidence includes 2,295 baseline input occurrences, 49,725 mutant input occurrences and 405 timing samples. All 15 payload hashes in the completion manifest matched. An earlier behavioral audit under Linux/Python 3.13.5 matched all recorded baseline outcomes and mutant mismatch indices; it did not independently remeasure Windows coverage or timing.

Mutation score (MS) is 100 × K/(K+S), with K and S the killed and survived outcomes on the common evaluable mutant set per module. No timeout, error, invalid outcome or common-set exclusion occurred; thus alternative treatment of unresolved outcomes does not alter this campaign. Mean suite scores give each suite equal weight, unlike pooled pair proportions, which weight larger mutant populations more heavily. All 65 distinct mutants were killed at least once across the campaign; this is not the pooled pair kill proportion.

H1 uses average ranks for ties and separate module correlations (constant vectors would be undefined). H2 matches module, budget, actual input count, common mutant set and both covered element counts across strategies. The primary rule does not require equal seed; same-seed and identical-element subsets are examined separately. Near coverage permits differences of at most five percentage points in both metrics. H3 pairs strategies by module, budget and seed, takes the median of three seed-level differences in each of nine module-budget conditions, and then the median of those nine values. No p-values or confidence intervals assuming independent observations are reported.

## 5. Results

All 81 suites and 1,755 pairs completed. Of the pairs, 1,014 were killed and 741 survived (57.78% pooled kill proportion). The three strategies each contribute 27 suites and 585 pairs.

| Strategy | Killed / pairs | Mean MS (%) | Median MS (%) | Mean LC (%) | Mean BC (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Example | 199 / 585 | 33.80 | 37.04 | 79.14 | 70.69 |
| Boundary | 458 / 585 | 79.99 | 81.48 | 90.34 | 85.88 |
| Property | 357 / 585 | 64.80 | 62.96 | 84.05 | 79.03 |

![Figure 1. Strategy scores.](../analysis/figures/main-001/01_strategy_scores.svg)

Boundary achieved the largest mean suite mutation score in every module. Increasing the nested budget improved the mean of each strategy, with the largest increase for boundary selection (64.69% at 10 inputs to 94.32% at 50 inputs). These repeated suites are not independent samples.

![Figure 2. Budget effect.](../analysis/figures/main-001/02_budget_effect.svg)

## 6. Research question evaluation

**RQ1/H1 — Coverage and mutation detection.** The module-level branch-coverage Spearman coefficients are 0.832182 (validator), 0.588425 (pricing) and 0.676608 (intervals). All three are positive and defined; the median of 0.676608 meets H1. The corresponding line-coverage coefficients have the same rounded values. Pooled line and branch coefficients are exploratory (0.729 and 0.724). Budget and module effects may contribute to the association; it does not imply a causal relationship.

![Figure 3. Branch coverage versus mutation score by module.](../analysis/figures/main-001/03_coverage_relationship.svg)

**RQ2/H2 — Equal coverage, unequal effectiveness.** Forty of 45 eligible comparisons (88.9%) exceed or meet the 10-point threshold. Of 16 eligible same-seed pairs, 12 meet the threshold. Five same-seed pairs cover exactly the same line and branch elements; two still differ by at least 10 points. The largest difference among primary comparisons is 61.54 points. Near-coverage matching identifies the same number of pairs because of the coarse coverage increments. For pricing at seed 101 and budget 25, example and boundary both reach 90% line and 87.5% branch coverage, yet obtain 44.44% and 81.48% mutation scores, a difference of 37.04 points. The exact-element subset is especially informative: coverage identity still does not encode which values were exercised. H2 is supported descriptively, not a population frequency estimate.

![Figure 4. Equal-coverage comparison and sensitivity subsets.](../analysis/figures/main-001/04_equal_coverage.svg)

**RQ3/H3 — Effectiveness and cost.** The median matched condition contrast is +24.00 percentage points for property minus example, above the +5-point criterion. Secondary contrasts are +40.74 for boundary minus example and +15.38 for boundary minus property. These medians are computed separately and need not add algebraically. Boundary leading property in the benchmark does not contradict H3, which compares property to example.

![Figure 5. Matched condition-level contrasts.](../analysis/figures/main-001/05_matched_contrasts.svg)

| Strategy | Median baseline suite runtime (µs) | Median input preparation (ms) |
| --- | ---: | ---: |
| Example | 47.8 | 0.372 |
| Boundary | 50.3 | 0.397 |
| Property | 48.7 | 43.374 |

![Figure 6. Computational cost measured on one machine.](../analysis/figures/main-001/06_computational_cost.svg)

Preparation and suite execution use different units and represent distinct costs. Property preparation includes generation of the 50-case pool even for the smaller budgets. The observed preparation overhead must not be interpreted as a per-case constant or a universal framework cost. The tiny uninstrumented runtime differences are descriptive and sensitive to measurement noise.

## 7. Discussion and threats to validity

Taken together, the results motivate using structural coverage alongside behavioral effectiveness, rather than treating one percentage as a sufficient quality target. For this benchmark, the domain-aware boundary catalog was particularly effective. The property generator improved on conventional examples but carried higher preparation cost. Future comparisons could vary generator distributions, catalog construction, target complexity and mutant operators, then evaluate real faults using a larger independently sampled design.

**Construct validity.** Mutation score measures detection of artificial changes, not real defects directly. The selected AST operators and the specification-derived oracle shape detection. Common specification errors remain possible. Equal counts are distinct from identical coverage elements; both comparisons are reported.

**Internal validity.** Frozen inputs, common oracles, mutant sets, nested budgets, fixed seeds and shuffled order control avoidable variation. The input catalogs and Hypothesis distributions differ in domain knowledge, valid/invalid balance and duplicate occurrences. Equal input counts do not control input complexity. Timing on one machine is susceptible to background load and warm-up effects.

**External validity.** Three small synthetic modules and 65 first-order mutants do not represent production applications, real defects, all mutation operators or all property-based testing practices. The observed strategy ranking is configuration-specific.

**Conclusion validity.** Shared mutants, modules, seeds and nested suites create dependence. Treating 1,755 pairs as independent replicates would exaggerate evidential strength. The thresholds are predeclared operational choices; support is descriptive. The pilot is excluded and no formal statistical significance or generalization is asserted.

**Reproducibility.** Source and dataset fingerprints, pinned dependencies, raw logs and deterministic analysis enable auditing; behavioral replay is not independent coverage or runtime measurement. The private repository requires authorized access.

## 8. Artifact availability and reproduction

The canonical repository is https://github.com/Amirgz-83/TestQuality-Lab (restricted access). The experimental source is `19e807acc8c589b916be9532873654184cb0beb1`; archived data commit `91ef390`; evidence/analysis milestone `v0.5.0` at `50cd32c4cc6904b05b7708e3320f5b9876b45821`. The dataset is `data/main/main-001/`; the completion manifest SHA-256 is `55905c6d110a60e132c47976375017b194e0472786163b77fdd175935d88b6f4`.

Reviewers can use [REPRODUCTION_GUIDE.md](REPRODUCTION_GUIDE.md), validate archived behavior with `scripts/validate_main.py`, regenerate tables with `scripts/analyze_results.py`, and regenerate the six vector figures with `scripts/plot_results.py` using fresh output paths. Development verification (`scripts/verify-development.py`) recorded 93 development and 9 regression tests passing at the analysis milestone. These checks are engineering evidence, not extra experimental observations. Google Drive contains human-readable reports and versioned documentation snapshots, not a replacement for the source repository. This draft is an independent portfolio artifact, not a published or peer-reviewed paper.

## 9. Conclusion

In the controlled Python benchmark, higher branch coverage was generally associated with greater mutant detection, yet suites with equal coverage sometimes differed substantially in detection. Property-based input generation improved on example-based input selection under the predefined matched criterion, while boundary-value input selection achieved the largest descriptive mean. All three predefined criteria are met without claims of statistical significance or universal superiority. The principal contribution is an auditable experimental artifact showing why coverage, behavioral effectiveness and execution cost should be interpreted together.

## References

[1] L. Inozemtseva and R. Holmes. 2014. Coverage Is Not Strongly Correlated with Test Suite Effectiveness. ICSE. https://doi.org/10.1145/2568225.2568271

[2] R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, and G. Fraser. 2014. Are Mutants a Valid Substitute for Real Faults in Software Testing? FSE. https://doi.org/10.1145/2635868.2635929

[3] M. Papadakis, D. Shin, S. Yoo, and D. H. Bae. 2018. Are Mutation Scores Correlated with Real Fault Detection? A Large Scale Empirical Study on the Relationship Between Mutants and Real Faults. ICSE. https://doi.org/10.1145/3180155.3180183

[4] S. Ravi and M. Coblenz. 2025. An Empirical Evaluation of Property-Based Testing in Python. Proceedings of the ACM on Programming Languages, 9 (OOPSLA2), Article 412. https://doi.org/10.1145/3764068
