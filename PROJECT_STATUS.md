# Project Status

Author: Amirhossein Goudarzi
Project: TestQuality Lab
Project ID: TQL-001
Start date: 2026-12-14
Version: 0.5.0
Current phase: Final Documentation
Progress: 25/31 tasks (80.6%)

## Completed phases

- Phase 0 - Initialization (5/5)
- Phase 1 - Research Design (5/5)
- Phase 2 - Implementation (6/6)
- Phase 3 - Experiments (5/5)
- Phase 4 - Analysis (4/4)

## Experimental evidence

- Pilot: 04b75c3; archive commit 53d2dc1; 15 pairs, no unresolved outcomes. Feasibility evidence only.
- Main: 19e807acc8c589b916be9532873654184cb0beb1; archive commit 91ef390.
- Main dataset: 81 baseline suites, 65 distinct mutants, 1,755 suite-mutant pairs.
- 1,014 killed and 741 survived outcomes; zero unresolved pairs.
- 2,295 baseline calls, 49,725 mutant calls, 405 timing samples.
- All 15 payload hashes verified; behavioral replay reported in the main validation record. Coverage and timing were not independently remeasured.
- 91 development and regression test methods passed locally; CI run #11 successful (25 s) as shown in the supplied run listing.
- Raw pilot and main data remain separate; no main rerun is needed for this dataset.
- Original protocol and hypothesis criteria remain unchanged.
- [Main results and validation](docs/MAIN_EXPERIMENT_RESULTS.md)
- [Pilot report](docs/PILOT_STUDY_REPORT.md)

## Completed analysis

- 102 local test methods passed (93 development, 9 regression); CI run #13 passed for the analysis commit, as shown in the supplied run listing. Final milestone CI remains pending.
- Analysis and six SVG figures regenerated from the recorded main dataset.
- H1: median module-level branch-coverage Spearman rho = 0.676608 (three defined modules).
- H2: 40/45 eligible comparisons met the 10 percentage-point threshold; 12/16 same-seed comparisons; 2/5 same-seed identical-element comparisons.
- H3: median matched condition improvement of property over example = 24 percentage points (5-point threshold).
- All three original descriptive criteria were met; no significance or universal generalization claims are made.
- [Statistical analysis](docs/STATISTICAL_ANALYSIS.md) and [Scientific figures and threats to validity](docs/SCIENTIFIC_VISUALIZATIONS.md).

## Final documentation (pending)

Final README, research report, reproduction guide, documentation synchronization, release v1.0.0, and academic portfolio preparation.

## Academic identity and technical decisions

- Author: Amirhossein Goudarzi; independent empirical software engineering research artifact.
- Documentation language: English; citation metadata: CITATION.cff.
- Python 3.12.2, pinned research dependencies, native Windows development, GitHub Actions.
- Python-first automation (ADR-001); source code, raw evidence and report sources maintained in GitHub.
- Google Drive stores readable academic PDF reports and versioned documentation snapshots. Uploads are manual; no live synchronization is claimed.
- Latest main PDF upload observed in the supplied Drive listing; online PDF bytes not independently retrieved.
- v0.4.0 documentation snapshot was uploaded and its downloaded-copy SHA256 matched. v0.5.0 snapshot and downloaded-copy verification remain pending.
- Google Cloud and Drive Desktop access previously failed. Full-text literature review and benchmark external validity remain limitations.

## Repository and academic reports

- [Repository](https://github.com/Amirgz-83/TestQuality-Lab)
- [Research roadmap](https://github.com/users/Amirgz-83/projects/2)
- [Repository Mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp)
- [Pilot PDF](https://drive.google.com/file/d/1Y8VrenFgkJuEbo1ooo_MLR9Gcpx77r9b/view)
- [Main experiment PDF](https://drive.google.com/file/d/1kwd9lQMyNco67kaCywty7BmH7BxBGHKU/view)

- [Statistical analysis PDF](https://drive.google.com/file/d/1R12pICFRccrF1wUxVMsNpYFQzem6L50N/view) (upload observed; online bytes not independently retrieved).
- Expected PDF SHA256: `c05f74ee5485f6624efbe3db569e227715d573d4a4de96d7e4ddcc82dc8d9bf4`.

Older status records remain available in Git history.
