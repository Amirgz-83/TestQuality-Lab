# Pilot Study Report

**TestQuality Lab — TQL-001**  
**Author:** Amirhossein Goudarzi  
**Date:** 14 December 2026 | **Pilot:** pilot-001 | **Protocol:** v1.0  
**Evidence revision:** 04b75c353ec42845d8f542cab0201a95148958f3

## 1. Objective and design

This pilot assesses the feasibility and integrity of a controlled empirical study of code coverage, mutation detection and execution cost. It is not part of the main dataset. The Validator module was evaluated with three input-selection strategies using a shared specification-derived oracle, ten inputs per suite, pilot seed 991 and mutation selection seed 4242. Five first-order mutants were selected from 25 eligible Validator candidates before outcomes were observed. The baseline and suite-mutant execution orders were deterministically randomized (seed 991). The per-pair timeout was five seconds; the baseline timing procedure used one warm-up and five measured repetitions.

## 2. Observed results

| Strategy | Killed / 5 | Survived | Mutation score | Line coverage | Branch coverage |
|---|---:|---:|---:|---:|---:|
| Example-based | 0 | 5 | 0% | 12/19 (63.16%) | 9/16 (56.25%) |
| Boundary-value | 1 | 4 | 20% | 14/19 (73.68%) | 11/16 (68.75%) |
| Property-based | 2 | 3 | 40% | 14/19 (73.68%) | 11/16 (68.75%) |

All three baseline suites passed. All 15 planned suite-mutant pairs completed, with 3 killed outcomes, 12 surviving outcomes and no timeout, error or invalid outcome. The common evaluable set contains all five selected mutants; no exclusions or retries were required. Two distinct mutants were killed by at least one suite.

| Strategy | Median baseline runtime (µs) | Input preparation (ms) |
|---|---:|---:|
| Example-based | 40.5 | 0.4662 |
| Boundary-value | 26.5 | 0.2583 |
| Property-based | 34.1 | 173.4060 |

Total mutation campaign wall time: 0.7905778 seconds, including controller overhead. Baseline timing excludes coverage instrumentation and input generation but includes the harness loop and outcome capture. Preparation time is a single observation per suite, not a stable comparative estimate.

## 3. Interpretation

Boundary-value and property-based suites attained the same statement and branch counts but different mutation scores (20% vs. 40%). Their covered statement and branch identities are not identical. This is a descriptive example of equal aggregate structural coverage with differing fault-detection effectiveness; it does not establish a general relationship or confirm a research hypothesis. The two detections for property-based input selection include an age-boundary change and an altered age-type guard. Three selected mutants survived all suites; survival is not proof of semantic equivalence.

## 4. Evidence audit and reproducibility

The supplied archive passed ZIP CRC checks and all six payload hashes matched completion.json. The stored protocol SHA256 matches the supplied protocol. The 15 unique suite-mutant pairs form a complete 3 × 5 matrix and match the recorded and independently reconstructed execution order. Each suite contains ten distinct inputs. All 30 baseline outcomes agree with the prior benchmark and reference oracle. Replaying all 150 mutant calls from the saved sources and cases reproduced every recorded mismatch index and final outcome. All 25 manifest sources compile and their AST fingerprints match using Python 3.12-style AST serialization (explicit empty fields on Python 3.13). Coverage counts, percentages and timing medians reconcile with the recorded values.

The replay used Python 3.13.5 in a separate environment; it verifies behavior, not the original Windows execution time or independent coverage instrumentation. The original run used Windows 10 and Python 3.12.2, Hypothesis 6.135.20, Coverage.py 7.13.3, attrs 26.1.0 and sortedcontainers 2.4.0. CI run #8 was observed successful (22 seconds); detailed hosted logs were not independently inspected.

## 5. Limitations and main-study readiness

This single-module, single-seed pilot has only five mutants and three dependent suites. No inferential tests, definitive strategy ranking or general runtime conclusions are warranted. Main evaluation should retain seeds 101, 202 and 303, nested budgets 10/25/50, all three modules, a shared per-module mutant pool and a separate raw dataset. The five-second timeout was adequate for these 15 pairs only. Record CPU and memory metadata before main evaluation; these were absent from the pilot configuration. Retain unresolved possible equivalents and report all exclusions, including timeout sensitivity, according to the original protocol. Do not modify the design to favor the observed pilot outcomes.

**Disposition:** Pilot evidence accepted for feasibility and behavioral consistency; main experiment not yet executed or authorized by this report. Preserve the raw pilot archive unchanged and validate the main controller against the predefined protocol before execution.

## 6. Evidence links

- [Exact experiment revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/04b75c353ec42845d8f542cab0201a95148958f3)
- [Experimental protocol](https://github.com/Amirgz-83/TestQuality-Lab/blob/04b75c353ec42845d8f542cab0201a95148958f3/docs/EXPERIMENTAL_PROTOCOL.md)
- [Pilot controller](https://github.com/Amirgz-83/TestQuality-Lab/blob/04b75c353ec42845d8f542cab0201a95148958f3/experiments/run_pilot.py)
- [GitHub Actions](https://github.com/Amirgz-83/TestQuality-Lab/actions)
- [Documentation mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp)

Original pilot-001.zip SHA256: `2b833982ad3111d730af4547c8ce47d9be35a31fb1e00febc675a5a943fd8622`

Source: locally executed pilot-001 dataset (seven files); repository and CI links require appropriate access. This is a technical research milestone report, not a peer-reviewed publication.
