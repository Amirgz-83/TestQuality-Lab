# Statistical Analysis of TestQuality Lab

**Author:** Amirhossein Goudarzi  
**Project:** TQL-001 | **Dataset:** main-001  
**Source revision:** `19e807acc8c589b916be9532873654184cb0beb1`  
**Status:** Descriptive analysis of the completed main campaign; no formal significance claims.

## Reproduction

From the repository root, run `python scripts/analyze_results.py` with the project virtual environment. The default input is `data/main/main-001` and the default output is `analysis/main-001`. To reproduce without overwriting an existing directory, supply a new `--output` path. No external packages are needed. Run `python -m unittest discover -s tests -p test_analysis.py -v` to verify the analysis implementation. All fifteen payload hashes, the complete suite and mutant matrix, common-set counts, coverage arithmetic, and timing samples are checked before analysis. The script is intentionally specific to this completed dataset (81 suites, 65 mutants and no unresolved outcomes or common-set exclusions); it rejects an incompatible dataset rather than silently changing the denominator.

## Analysis design

The original protocol and hypothesis document remain authoritative and unchanged. Each suite contributes one mutation score, computed anew from its evaluated mutant outcomes. The arithmetic mean gives every suite equal weight, while pooled killed/pair counts give every suite-mutant pair equal weight. These quantities are not interchangeable. Correlations use average ranks for ties and are undefined for constant vectors. Module-level branch-coverage correlations form the primary H1 assessment. Line coverage, pooled and budget-specific correlations are exploratory.

H2 includes every cross-strategy comparison with the same module, budget, actual executed count, common mutant set, and equal covered line and branch counts. A same-seed subset is reported separately, because the hypothesis does not explicitly require matching seeds. Exact covered-element identities are also compared; equal counts alone do not imply identical elements. The secondary near-coverage comparison requires differences no greater than five percentage points in both coverage metrics. H3 pairs strategies by module, budget and seed, takes the median of the three seed-level differences within each of nine module-budget conditions, and then takes the median of the nine condition medians. Runtime and input preparation are analyzed separately, and mutation execution duration includes subprocess overhead.

## Results

| Strategy | Mean suite MS (%) | Median suite MS (%) | Killed / pairs | Median baseline runtime (us) | Median preparation (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Example | 33.80 | 37.04 | 199 / 585 | 47.8 | 0.372 |
| Boundary | 79.99 | 81.48 | 458 / 585 | 50.3 | 0.397 |
| Property | 64.80 | 62.96 | 357 / 585 | 48.7 | 43.374 |

- **H1: Supported (descriptive).** Branch-coverage Spearman coefficients: validator 0.832, pricing 0.588, intervals 0.677; median 0.677. All three coefficients are defined and positive.
- **H2: Supported (descriptive).** Forty of 45 eligible cross-strategy comparisons meet the predefined 10 percentage-point threshold. In the same-seed subset, 12 of 16 meet it. Five same-seed comparisons have identical covered element identities, and two of those meet the threshold. Maximum observed difference is 61.54 percentage points. The near-coverage rule identifies the same number of pairs in this dataset, given its coarse coverage increments.
- **H3: Supported (descriptive).** Median condition-level improvement of property over example is 24.00 percentage points, exceeding the predefined 5-point threshold. Boundary over example is 40.74 points; boundary over property is 15.38 points. The latter comparisons are secondary, not H3.

There were 1,014 killed and 741 survived pairs, with no timeout, error or invalid final outcome and no common-set exclusions. Reclassifying timeouts as killed or survived therefore leaves these results unchanged. This statement applies to the recorded campaign only.

## Output files

- `suite_metrics.csv`: one row per suite, joined and recalculated from the source tables.
- `descriptive_statistics.csv`: strategy, module and budget summaries.
- `correlations.csv`: primary and exploratory rank correlations.
- `equal_coverage_pairs.csv`, `near_coverage_pairs.csv`: every eligible comparison, not a selected subset.
- `matched_seed_differences.csv`: signed paired differences in effectiveness and runtime.
- `condition_differences.csv`: medians within module-budget conditions.
- `hypothesis_evaluation.json`: predefined classifications, thresholds evaluated and input fingerprint.

## Interpretation and limitations

This is a small benchmark of three deliberately constructed Python modules and first-order AST mutants, not a representative sample of production software. Coverage and mutation score measure different aspects of testing. Mutation detection is a surrogate for fault detection, and no empirical claim about real defects follows automatically. Although all 65 selected mutants were detected by at least one suite in the full campaign, this does not establish generality for other operators or programs. The strategies use a common oracle; implementation and oracle assumptions can affect the results. Boundary catalogs reflect knowledge of the specifications, and the property-based generation configuration is only one possible implementation of that strategy. Repeated and nested suites share inputs, modules and mutants, so the 81 suites and 1,755 pairs are not independent observations. Timing was recorded on one Windows machine and is susceptible to system noise and workload effects; coverage and timing were not independently remeasured in the external audit. Thresholds are operational choices fixed in the original study, not universally established standards. No p-values or confirmatory claims are made. Scientific visualizations and the final research report will use these same derived data without altering raw observations.
