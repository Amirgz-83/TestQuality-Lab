# Main Experiment 001 — Results and Data Validation

**Project:** TestQuality Lab (TQL-001)  
**Author:** Amirhossein Goudarzi  
**Date:** 2026-12-14  
**Status:** Validated empirical dataset; descriptive results, before formal hypothesis assessment  
**Source revision:** `19e807acc8c589b916be9532873654184cb0beb1`

## Experimental design and environment

The main study compared example-based, boundary-value and Hypothesis-based input selection with a common specification-derived oracle. Three synthetic Python modules, three seeds (101, 202, 303), and three nested input budgets (10, 25, 50) yielded 81 suites and 1,755 suite-mutant pairs across 65 first-order AST mutants (25 validator, 27 pricing, 13 intervals). The pilot was excluded. The primary environment was Windows 10, Python 3.12.2, Intel Core i5-9400F, six logical CPUs and 17,114,857,472 bytes of reported physical RAM. Coverage.py 7.13.3 and Hypothesis 6.135.20 were recorded. Mutation execution took 93.802 s, excluding input preparation and baseline measurement.

## Evidence validation

All 15 SHA-256 hashes listed in completion.json matched the corresponding archive members. The 16-file evidence set contains its own completion manifest. The normalized protocol hash, 65 regenerated mutant identifiers and AST fingerprints, nested suite prefixes, deterministic baseline and mutation execution order, all 1,755 pair records, CSV mirrors, coverage arithmetic and 405 timing samples were verified. All 2,295 baseline input occurrences agreed with the independent oracle; all 49,725 mutant calls were replayed and every mismatch-index list and final outcome matched. Behavioral replay used the previously supplied benchmark and engine sources under Linux/Python 3.13.5; AST dumps included empty fields to match the Python 3.12 fingerprint convention. It did not independently reproduce Windows coverage or timing measurements. The repository itself is private; the source revision and CI success were evidenced by the supplied logs and screenshot.

## Descriptive results

| Strategy | Killed / 585 pairs | Mean suite MS (%) | Median suite MS (%) | Mean LC (%) | Mean BC (%) |
|---|---:|---:|---:|---:|---:|
| Example | 199 | 33.80 | 37.04 | 79.14 | 70.69 |
| Boundary | 458 | 79.99 | 81.48 | 90.34 | 85.88 |
| Property | 357 | 64.80 | 62.96 | 84.05 | 79.03 |

The mean gives equal weight to each of the 27 suites per strategy. Across all pairs, 1,014 were killed and 741 survived (57.78% pooled kill proportion). All 65 mutants were killed at least once across the campaign; no timeout, error, invalid outcome or common-set exclusion occurred. The pooled proportion is not the percentage of distinct mutants detected. Boundary selection led the descriptive mean in each module, unlike the pilot ordering.

| Budget | Example mean MS (%) | Boundary mean MS (%) | Property mean MS (%) |
|---:|---:|---:|---:|
| 10 | 30.95 | 64.69 | 60.47 |
| 25 | 33.07 | 80.97 | 64.37 |
| 50 | 37.38 | 94.32 | 69.57 |

## Initial observations linked to the research questions

**RQ1:** Module-level Spearman rank correlations for coverage versus mutation score were 0.832 (validator), 0.588 (pricing) and 0.677 (intervals), for both line and branch coverage. The median module coefficient was 0.677 for each metric. Exploratory pooled coefficients were 0.729 (line) and 0.724 (branch). No independence-based significance claim is made.

**RQ2:** Of 81 unordered, cross-strategy comparisons matched by module, seed and budget, 16 matched both line and branch coverage counts; all 16 had different mutation scores. For example, pricing, seed 101, budget 25: Boundary and Example both reached 90% line and 87.5% branch coverage; their mutation scores were 81.48% and 44.44%, respectively. Equal counts do not necessarily establish identical covered elements.

**RQ3:** The median of the nine module-budget condition medians (each computed across three seed blocks) was +40.74 percentage points for Boundary minus Example, +24.00 for Property minus Example, and +15.38 for Boundary minus Property. Across the 27 suites per strategy, median suite runtimes were 47.8, 50.3 and 48.7 microseconds (Example, Boundary, Property); median preparation times were 0.372, 0.397 and 43.374 milliseconds, respectively. Preparation is a separate, one-off recorded cost per suite; timing comparisons are descriptive.

## Limitations and next step

Nine interval property-based suites contain repeated input occurrences; the protocol explicitly counts duplicates toward the execution budget. All 81 requested budgets were met. The design compares input-selection strategies, not all features of testing frameworks. Nested budgets, common mutants and repeated seed blocks prevent treating 1,755 pairs as independent observations. Three synthetic modules limit external validity; the shared oracle and mutation operators influence detection. No formal hypothesis verdict is made until the authoritative RESEARCH_HYPOTHESES.md criteria are reviewed. Preserve the original evidence without editing completion.json or rerunning the experiment to obtain more favorable results.

## Reproducibility and references

- [Source revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/19e807acc8c589b916be9532873654184cb0beb1)
- [Experimental protocol](https://github.com/Amirgz-83/TestQuality-Lab/blob/19e807acc8c589b916be9532873654184cb0beb1/docs/EXPERIMENTAL_PROTOCOL.md)
- [GitHub Actions](https://github.com/Amirgz-83/TestQuality-Lab/actions)
- Raw dataset: `main-001.zip`; SHA-256: `b57db086e8f9844986fc2b4571888bf40b554bc5c35e2526ee162b2b051aae05`.
- Intended repository evidence path: `data/main/main-001/`. Audit tool: `scripts/validate_main.py`.

Independent research portfolio artifact; not a peer-reviewed publication.
