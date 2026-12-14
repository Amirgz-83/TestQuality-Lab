# TestQuality Lab

**An Empirical Evaluation of Software Test Quality Using Code Coverage and Mutation Testing**

Amirhossein Goudarzi · TQL-001 · Independent empirical software engineering research portfolio

**Released:** [`v1.0.0`](https://github.com/Amirgz-83/TestQuality-Lab/releases/tag/v1.0.0) · **Evidence milestone:** `v0.5.0`

## Overview

TestQuality Lab investigates whether structural code coverage adequately describes test effectiveness, and how example-based, boundary-value and property-based input selection compare under controlled input budgets. Three deterministic Python modules, specification-derived shared oracles and first-order AST mutation testing form a compact, auditable benchmark. This is independent research, not a peer-reviewed publication.

The completed main campaign contains **81 suites, 65 distinct mutants and 1,755 suite-mutant pairs** (1,014 killed; 741 survived; zero unresolved). All 15 payload hashes matched. The separate pilot is excluded from the main dataset. At evidence milestone `v0.5.0`, 93 development and 9 regression tests passed; the supplied CI record includes 15 successful runs through release, and the final local verification passed all 102 test methods.

## Key results

| Input selection | Mean suite mutation score | Median suite mutation score | Killed / pairs |
| --- | ---: | ---: | ---: |
| Example | 33.80% | 37.04% | 199 / 585 |
| Boundary | 79.99% | 81.48% | 458 / 585 |
| Property | 64.80% | 62.96% | 357 / 585 |

![Strategy scores](analysis/figures/main-001/01_strategy_scores.svg)

- **RQ1/H1:** median module-level branch coverage Spearman rho = 0.676608; all three module coefficients are defined and positive.
- **RQ2/H2:** 40 of 45 eligible equal-coverage comparisons meet the 10 percentage-point threshold; 12/16 in the same-seed subset and 2/5 in the same-seed subset with identical covered elements.
- **RQ3/H3:** median matched property-minus-example condition contrast = +24 percentage points (predefined threshold +5). Boundary selection has the highest descriptive mean in this benchmark; its advantage is not a universal ranking.

All three predefined descriptive criteria are met. No significance tests or population inference are claimed. Coverage counts are not the same as covered element identities. Nested budgets and common mutants induce dependence; mutation detection is not direct evidence of real defect detection. See [statistical analysis](docs/STATISTICAL_ANALYSIS.md) and [validity assessment](docs/SCIENTIFIC_VISUALIZATIONS.md).

## Experimental design

| Factor | Configuration |
| --- | --- |
| Modules | Registration validator, integer pricing, inclusive date intervals |
| Strategies | Example catalog, boundary catalog, Hypothesis-generated inputs |
| Budget / seed | 10, 25, 50 nested cases; 101, 202, 303 |
| Mutants | 25 validator, 27 pricing, 13 intervals; five AST operator categories |
| Environment | Windows 10, Python 3.12.2, Coverage.py 7.13.3, Hypothesis 6.135.20 |

The shared oracle isolates input-selection effects. Inputs and mutant identifiers are frozen; baseline coverage and timing are measured separately from subprocess-isolated mutation execution. See [experimental protocol](docs/EXPERIMENTAL_PROTOCOL.md), [hypotheses](docs/RESEARCH_HYPOTHESES.md), [architecture](docs/SOFTWARE_ARCHITECTURE.md) and [main experiment](docs/MAIN_EXPERIMENT.md).

## Reproduce the archived findings

Use an authorized checkout of this private repository. Use Python 3.12.2 and the pinned dependencies. The release documentation includes the guide; the fixed `v0.5.0` tag remains the analysis baseline and predates the guide. The published `v1.0.0` tag includes both the baseline evidence and the final documentation.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe scripts\verify-development.py
.\.venv\Scripts\python.exe scripts\analyze_results.py --output "..\tql-review-analysis-001"
.\.venv\Scripts\python.exe scripts\plot_results.py --output "..\tql-review-figures-001"
```

Choose fresh output directories. The programs reject existing output directories. Do not overwrite the archived dataset. For full behavioral audit instructions, setup details, output hashes and limitations, see [Reproduction Guide](docs/REPRODUCTION_GUIDE.md). The earlier behavioral audit matched 2,295 baseline and 49,725 mutant input occurrences; it did not independently remeasure Windows coverage or timing.

## Research artifacts

| Artifact | Location |
| --- | --- |
| Research manuscript (draft for review) | [Research report](docs/RESEARCH_REPORT.md) |
| Reproduction guide | [Guide](docs/REPRODUCTION_GUIDE.md) |
| Research design | [Proposal](docs/RESEARCH_PROPOSAL.md), [Questions](docs/RESEARCH_QUESTIONS.md), [Hypotheses](docs/RESEARCH_HYPOTHESES.md), [Protocol](docs/EXPERIMENTAL_PROTOCOL.md) |
| Background | [Literature review](docs/LITERATURE_REVIEW.md), [References](docs/REFERENCES.md) |
| Raw evidence | [Main dataset](data/main/main-001/), [Pilot dataset](data/pilot/pilot-001/) |
| Results | [Main results](docs/MAIN_EXPERIMENT_RESULTS.md), [Analysis tables](analysis/main-001/), [Hypothesis evaluation](analysis/main-001/hypothesis_evaluation.json) |
| Scientific figures | [Six SVG figures](analysis/figures/main-001/), [Validity assessment](docs/SCIENTIFIC_VISUALIZATIONS.md) |
| Development and CI | [Verification](docs/IMPLEMENTATION_VERIFICATION_REPORT.md), [CI documentation](docs/CONTINUOUS_INTEGRATION.md), [GitHub Actions](https://github.com/Amirgz-83/TestQuality-Lab/actions) |
| Project governance | [Checklist](CHECKLIST.md), [Status](PROJECT_STATUS.md), [Changelog](CHANGELOG.md), [Citation](CITATION.cff) |

### Evidence provenance

- Experimental source: [19e807acc8c589b916be9532873654184cb0beb1](https://github.com/Amirgz-83/TestQuality-Lab/tree/19e807acc8c589b916be9532873654184cb0beb1)
- Archived data commit: `91ef390`; analysis commit: `5bc2c74`; evidence milestone: `50cd32c4cc6904b05b7708e3320f5b9876b45821` (`v0.5.0`).
- Completion manifest SHA-256: `55905c6d110a60e132c47976375017b194e0472786163b77fdd175935d88b6f4`.
- Original main evidence ZIP SHA-256: `b57db086e8f9844986fc2b4571888bf40b554bc5c35e2526ee162b2b051aae05`.

## Academic reports and documentation mirror

Google Drive complements the canonical Git repository with readable PDFs and manually verified documentation snapshots. Permissions may be restricted; the mirror is not a complete code or data backup.

| Report | PDF (Drive) | SHA-256 of local report |
| --- | --- | --- |
| Implementation verification | [PDF](https://drive.google.com/file/d/13FNDB1uEYhRRQdTEIC2OF6AJeBSWjUIX/view) | `941ab5e1abe1351ff1c2cc38e0c4de1c619b92460c5a911efba8f01eda4dce72` |
| Pilot study | [PDF](https://drive.google.com/file/d/1Y8VrenFgkJuEbo1ooo_MLR9Gcpx77r9b/view) | `d066baace9be2e8a8f740e407ce7f17c9e397ff1dede1f42d7a60a24912f5a75` |
| Main experiment | [PDF](https://drive.google.com/file/d/1kwd9lQMyNco67kaCywty7BmH7BxBGHKU/view) | `c588a73451bdef491137497841995bf8e64b449a0e8dfef07cc98f2cca7884d7` |
| Statistical analysis | [PDF](https://drive.google.com/file/d/1R12pICFRccrF1wUxVMsNpYFQzem6L50N/view) | `c05f74ee5485f6624efbe3db569e227715d573d4a4de96d7e4ddcc82dc8d9bf4` |
| Research paper (draft) | [PDF](https://drive.google.com/file/d/1uM0rySOSHQpmvV0D3MWav8p2BEGqA7gZ/view) | `99df015044efd69c87b3d99a47e9377c3246638bd3d9f9384a6e72ee7f96846d` |
| Academic presentation | [PDF](https://drive.google.com/file/d/1gsR4oc5_0FGp6DGcJ6eZUG-eMHDeKBRn/view) | `fd1925194f02f1117cef670ad2dd6b6eb8bd7e2be12c83ac18b240a90a361b7b` |

[Editable presentation (PPTX)](https://drive.google.com/file/d/1Dcz729oEnseIMbHdVSI1u4uAZRAaD_fk/view) · SHA-256: `d69b0de3e141187763ec1e5cabb56c723d73e3eebd222c0f17219fe210068623` · [Academic portfolio and interview guide](docs/ACADEMIC_PORTFOLIO.md).

[Repository Mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp) — export selected documentation from a clean synchronized `main` using `python scripts/export_docs.py`, upload ZIP and checksum, download ZIP and verify using `--verify-copy`. See [ADR-001](docs/adr/ADR-001-PYTHON-AUTOMATION.md).

## Roadmap and citation

All six phases are complete (31/31 tasks). The release was published and its downloaded documentation snapshot verified; see [project closure audit](docs/PROJECT_CLOSURE.md). This administrative record is on main; the published tag remains unchanged. Follow [CHECKLIST.md](CHECKLIST.md) for authoritative task status. Cite the actual reviewed release using [CITATION.cff](CITATION.cff). Project profile: [Amirhossein Goudarzi](https://github.com/Amirgz-83).



## Additional implementation and milestone references

- [Research Design Brief](docs/RESEARCH_DESIGN_BRIEF.md)
- [Core Modules](docs/CORE_MODULES.md)
- [Unit Testing and Oracles](docs/UNIT_TESTING_AND_ORACLES.md)
- [Boundary-Value Testing](docs/BOUNDARY_VALUE_TESTING.md)
- [Property-Based Testing](docs/PROPERTY_BASED_TESTING.md)
- [Mutation Engine](docs/MUTATION_ENGINE.md)
- [Mutation Execution](docs/MUTATION_EXECUTION.md)
- [Baseline Measurement](docs/BASELINE_MEASUREMENT.md)
- [Pilot Study Report (Markdown)](docs/PILOT_STUDY_REPORT.md)
- [Experiment source revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/04b75c353ec42845d8f542cab0201a95148958f3)

Earlier planning documents preserve their original historical status; the current summary above supersedes outdated status statements. [Original milestone README](https://github.com/Amirgz-83/TestQuality-Lab/blob/50cd32c4cc6904b05b7708e3320f5b9876b45821/README.md).
