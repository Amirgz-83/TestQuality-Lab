# Software Implementation and Verification Report

**Author:** Amirhossein Goudarzi  
**Project:** TestQuality Lab (TQL-001)  
**Research field:** Empirical Software Engineering  
**Milestone:** v0.3.0 | Implementation and development verification  
**Evidence revision:** `1e55c03` | **Report date:** 14 December 2026

## Abstract

This milestone implements a deterministic Python benchmark and a controlled input-preparation framework for comparing structural coverage, mutation detection and execution cost. Development verification succeeded locally and in the first GitHub Actions workflow. The study is ready to progress to mutation-engine development and pilot validation; no main experimental outcomes have been collected.

## 1. Implementation and traceability

| Component | Implementation and verification purpose |
| --- | --- |
| Input validator | Registration rules: age, ASCII credentials and length boundaries |
| Pricing engine | Integer-cent arithmetic, volume discounts and member discounts |
| Date and interval logic | Inclusive overlap, date validation and boundary behavior |
| Reference oracles | Separately expressed specifications; expected return or exception |
| Input preparation | Example, boundary and Hypothesis-generated cases; shared oracle |

Functional contracts precede implementation. The benchmark is separated from its oracles, input generators and future measurement harness. The shared oracle reduces uncontrolled differences in assertions and is checked against independently specified examples; it is not a proof of correctness.

## 2. Observed development verification

| Verification category | Passed / executed |
| --- | ---: |
| Core smoke and regression | 9 / 9 |
| Functional contracts | 6 / 6 |
| Oracle protocol | 9 / 9 |
| Boundary contracts | 3 / 3 |
| Input preparation | 7 / 7 |
| Property-based verification | 8 / 8 |
| Total | 42 / 42 |

Local environment: Windows 10 (build 19043), Python 3.12.2. The 33 development methods ran in 3.549 s and nine smoke methods in 0.001 s. No failures were reported. Dependency compatibility passed. These durations describe development verification only, not controlled benchmark performance.

## 3. Experimental readiness and reproducibility

The six example and boundary catalogs contain 408 entries in total (194 example; 214 boundary). All three input-selection strategies verified 27 conditions each, giving 81 prepared suite conditions: 3 modules × 3 strategies × 3 budgets × 3 seed blocks. Budgets are 10, 25 and 50 cases; main seeds are 101, 202 and 303, with 991 reserved for the pilot. Nested sequences and equal requested lengths were verified. Inputs must still be persisted before the mutation campaign; the condition count is not an independent sample size.

Pinned research dependencies: Hypothesis 6.135.20, SortedContainers 2.4.0 and attrs 26.1.0. From the repository root, install with `python -m pip install -r requirements-research.txt` and execute `python scripts/verify-development.py` in a Python 3.12 environment.

## 4. Continuous integration evidence

GitHub Actions, Continuous Integration #1, completed successfully for commit `1e55c03` on main. The run listing shows a green success indicator and a 24-second duration. The workflow configures Ubuntu 24.04 and Python 3.12, with read-only repository permissions. The exact hosted Python patch version and detailed hosted logs were not inspected for this report. Evidence is based on the supplied local console transcript and workflow screenshot. No cross-platform timing comparison is claimed.

## 5. Scientific limitations and next milestone

The study uses three synthetic modules, a shared oracle and selected input distributions. It primarily compares input selection rather than every aspect of property-based testing. Passing tests does not establish defect absence, real-fault detection or superiority of any strategy. Full-text literature review, AST mutation-engine validation, frozen-input persistence, pilot execution and main data collection remain pending. Protocol changes must be recorded before the main experiment.

## 6. Evidence and portfolio navigation

- [Verified source revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/1e55c03)
- [Functional specifications](https://github.com/Amirgz-83/TestQuality-Lab/blob/1e55c03/docs/SOFTWARE_ARCHITECTURE.md) | [Test oracles](https://github.com/Amirgz-83/TestQuality-Lab/blob/1e55c03/docs/UNIT_TESTING_AND_ORACLES.md)
- [Experimental protocol](https://github.com/Amirgz-83/TestQuality-Lab/blob/1e55c03/docs/EXPERIMENTAL_PROTOCOL.md) | [Academic references](https://github.com/Amirgz-83/TestQuality-Lab/blob/1e55c03/docs/REFERENCES.md)
- [CI workflow](https://github.com/Amirgz-83/TestQuality-Lab/blob/1e55c03/.github/workflows/ci.yml) | [Actions run history](https://github.com/Amirgz-83/TestQuality-Lab/actions)
- [Documentation mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp)

GitHub is the authoritative technical repository; Google Drive provides readable milestone reports and versioned snapshots. Links may require authorized access. This report is prepared for the v0.3.0 milestone and refers to the verified implementation revision, not a later documentation-only commit. It is an academic portfolio artifact, not a peer-reviewed publication.
