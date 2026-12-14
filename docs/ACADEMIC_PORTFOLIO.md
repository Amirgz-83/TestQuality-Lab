# Academic portfolio and interview guide

Amirhossein Goudarzi | TQL-001 | Evidence milestone v0.5.0 | 14 December 2026

Independent empirical software engineering study; not a published or peer-reviewed paper. Review and adapt all CV wording to reflect your actual contribution and disclose assistance where required. The private repository and Drive files require authorized access.

## CV project entry (adapt after author review)

**TestQuality Lab — Independent empirical software engineering project**  
Python, Hypothesis, Coverage.py, Git, GitHub Actions | December 2026

- Evaluated example-based, boundary-value and property-based input selection in a controlled benchmark of three Python modules, with 81 suites, 65 first-order AST mutants and 1,755 suite-mutant pairs.
- Compared structural coverage and mutation detection using predefined descriptive criteria; documented equal-coverage cases with substantially different mutation scores.
- Maintained a reproducible evidence package with frozen inputs, raw outcomes, SHA-256 manifests, six scientific figures and 102 passing automated tests.

Project: https://github.com/Amirgz-83/TestQuality-Lab (access on request). Use only bullets that accurately describe your own work; do not describe the manuscript as published, peer reviewed or a sole unaided contribution unless that is true.

## 60-second overview (practice draft)

TestQuality Lab investigates whether structural coverage is sufficient to describe test quality. I used a controlled Python benchmark with a common oracle to compare three input-selection strategies at matched budgets. Across 81 suites and 1,755 suite-mutant pairs, the boundary strategy had the highest mean mutation score, and property-based selection improved on conventional examples under the predefined matched criterion. The most informative result was that equal line and branch coverage could coexist with large differences in mutation detection. The dataset, analysis and figures are archived for reproduction. The study is deliberately small, uses artificial mutants, and supports descriptive conclusions only. Before presenting, explain your individual contribution and any external assistance in your own words.

## Interview preparation

1. **What is your research question?** Whether structural coverage and mutation detection provide complementary evidence, and how input selection affects that relationship under matched budgets.
2. **Why mutation testing?** It measures whether a suite detects controlled artificial changes. It is a behavioral proxy, not proof of real-fault detection.
3. **How was the comparison controlled?** Shared specification-derived oracle and mutant set per module, frozen inputs, matched budgets, fixed seeds and reproducibly shuffled execution order. Distributions and domain knowledge differ across strategies.
4. **What is the experimental unit?** The design has 81 suites and 1,755 suite-mutant pairs. The pairs are not independent replicates; nested budgets and shared mutants induce dependence.
5. **How do you calculate mutation score?** 100 × killed / (killed + survived) on the common evaluable set. There were no unresolved outcomes or exclusions in the main campaign.
6. **What is the most important result?** In pricing at seed 101 and budget 25, example and boundary suites both achieve 90% line and 87.5% branch coverage, but mutation scores are 44.44% and 81.48%. These are equal coverage counts, not necessarily identical covered elements. Two of five same-seed identical-element pairs also differ by at least 10 percentage points.
7. **What does H1 establish?** The median module-level Spearman coefficient was 0.676608; all three coefficients were positive and defined. It meets a descriptive rule, not a causal or significance claim.
8. **Why did boundary selection lead?** The domain-aware catalog is particularly effective for these contracts and mutation operators. The result is configuration-specific; the comparison does not establish universal strategy superiority.
9. **How is H3 calculated?** Pair property and example by module, budget and seed; take a median of the three differences per module-budget condition; then take the median of the nine condition medians. The result is +24 percentage points, above the +5-point criterion.
10. **What are the main limitations?** Small synthetic benchmark, artificial mutants, possible shared oracle errors, unequal input distributions, dependent observations and single-machine timing.
11. **Can others reproduce the results?** Authorized reviewers can validate the archived behavioral outcomes, regenerate statistics and six SVG figures, and run development verification. Behavioral replay does not independently reproduce Windows coverage or runtime measurements.
12. **What would you change next?** Add independently sampled modules, real faults, more mutation operators and systematically varied input-generation configurations; design inference around independent units.

## Presentation and demonstration checklist

- Rehearse the 12-slide deck in your own words (suggested 8–10 minutes, not a required duration).
- Be able to explain one benchmark contract, one mutation, one oracle comparison and one statistical criterion without reading slides.
- Show `docs/REPRODUCTION_GUIDE.md`, `analysis/main-001/hypothesis_evaluation.json` and the SVG figures in an authorized checkout.
- Keep the actual source/data revisions separate from the evidence milestone and the eventual release tag.
- Use the PDF and PPTX for academic review; preserve speaker notes in the PPTX.
- Confirm access permissions before sharing a portfolio with an admissions committee.

## Evidence links

- [Research manuscript source](RESEARCH_REPORT.md)
- [Reproduction guide](REPRODUCTION_GUIDE.md)
- [Statistical analysis](STATISTICAL_ANALYSIS.md)
- [Validity assessment and figures](SCIENTIFIC_VISUALIZATIONS.md)
- [Research paper PDF (Drive)](https://drive.google.com/file/d/1uM0rySOSHQpmvV0D3MWav8p2BEGqA7gZ/view?usp=drive_link)

- [Presentation PDF](https://drive.google.com/file/d/1gsR4oc5_0FGp6DGcJ6eZUG-eMHDeKBRn/view)
- [Presentation PPTX](https://drive.google.com/file/d/1Dcz729oEnseIMbHdVSI1u4uAZRAaD_fk/view)

The recorded hashes identify the generated local artifacts; online bytes have not been independently retrieved.
