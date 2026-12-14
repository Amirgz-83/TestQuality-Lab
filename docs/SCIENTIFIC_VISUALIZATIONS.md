# Scientific Visualizations and Validity Assessment

**Author:** Amirhossein Goudarzi  
**Project:** TQL-001 | **Dataset:** main-001  
**Experimental source:** `19e807acc8c589b916be9532873654184cb0beb1`  
**Scope:** Independent research portfolio; descriptive evidence, not a peer-reviewed publication.

## Reproduction and figures

Run `python scripts/plot_results.py` from the project root with the virtual environment. The renderer uses only the Python standard library and the existing analysis engine. It revalidates the raw dataset before rendering; no raw files are changed. Default output: `analysis/figures/main-001/`. Use a fresh `--output` directory for reproduction. `manifest.json` records the source revision, completion fingerprint and the SHA256 of every SVG. Use `python -m unittest discover -s tests -p test_figures.py -v` to verify deterministic output, vector validity and output safeguards.

![Strategy scores](../analysis/figures/main-001/01_strategy_scores.svg)

Figure 1. Equal-weight suite mean and median mutation scores (27 suites per strategy). These means differ from pooled pair proportions because module mutant populations differ.

![Budget effect](../analysis/figures/main-001/02_budget_effect.svg)

Figure 2. Mean mutation score by budget (nine suites per strategy and budget). Nested budgets share inputs; connected points do not imply independent samples.

![Coverage relationship](../analysis/figures/main-001/03_coverage_relationship.svg)

Figure 3. Branch coverage and mutation score, faceted by module (27 suites per module). Coincident points may overlap; no jitter or fitted trend is introduced.

![Equal coverage](../analysis/figures/main-001/04_equal_coverage.svg)

Figure 4. H2 primary and sensitivity subsets. Forty of 45 primary comparisons meet the 10 percentage-point threshold; 12 of 16 same-seed pairs and two of five same-seed pairs with identical covered elements meet it. Subsets overlap.

![Matched contrasts](../analysis/figures/main-001/05_matched_contrasts.svg)

Figure 5. Median of within-condition median seed differences (nine module-budget conditions). H3's predeclared five-point threshold is shown only on the property-minus-example contrast.

![Cost](../analysis/figures/main-001/06_computational_cost.svg)

Figure 6. Median baseline execution and input preparation durations on one machine, using distinct units and scales; these measurements should not be conflated.

## Research question evaluation

H1 meets the descriptive criterion (median module-level branch-coverage Spearman rho = 0.676608; three defined coefficients). H2 meets the criterion above, including exact-element sensitivity evidence. H3 meets the criterion (24 pp property-minus-example, threshold 5 pp). Boundary testing shows a higher descriptive mean than property testing on this benchmark; this is not a contradiction of H3, which compares property with example testing. The primary experiment does not incorporate pilot results. No significance testing or general population inference was performed.

## Threats to validity

| Type | Limitation and mitigation |
| --- | --- |
| Construct | Mutation score is a surrogate for real fault detection. A common specification-derived oracle supports consistent evaluation but does not eliminate shared specification errors. Equal coverage counts do not imply equal element identities; exact-element comparisons are separately reported. |
| Internal | Fixed seeds, nested budgets, shared mutant populations, frozen inputs and randomized execution order reduce avoidable variation. Strategy catalogs and generators use different distributions and domain knowledge. Timing on one host remains sensitive to background load, warm-up and measurement overhead. |
| External | Three purpose-built Python modules, 65 selected first-order mutants and three seeds cannot represent all production systems or testing tools. Results apply to these configurations; property-based input generation is not a universal implementation of property-based testing. |
| Conclusion | Suites share modules, seeds, mutants and nested inputs. Pair counts are not independent sample sizes. The predefined thresholds are operational choices, not universal standards; results are descriptive and no p-values are claimed. |
| Reproducibility | Hash verification, source revision, raw logs and executable analysis enable auditing. Behavioral replay does not independently remeasure Windows timings or coverage. No unresolved or excluded mutants were recorded in this campaign, so alternative timeout treatment does not affect its scores. |

The original protocol and hypotheses remain unchanged. See [Statistical analysis](STATISTICAL_ANALYSIS.md) and [Main experiment results](MAIN_EXPERIMENT_RESULTS.md) for tables and evidence. The companion PDF is a readable rendering of these conclusions and figures; GitHub is the canonical source of code and data.
