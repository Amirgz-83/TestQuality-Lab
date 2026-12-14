# Reproduction and artifact verification guide

**TestQuality Lab (TQL-001)**  
**Author / project owner:** Amirhossein Goudarzi  
**Dataset:** `main-001` · **Analysis baseline:** `v0.5.0` (50cd32c4cc6904b05b7708e3320f5b9876b45821)

## 1. What can be reproduced?

This guide separates verification of the recorded evidence, regeneration of the descriptive statistics and figures, and collection of a new experimental dataset. The first two reproduce the reported results without running another campaign. The third is optional and must not replace `main-001`. Coverage and timing are recorded measurements; behavioral replay does not independently remeasure either.

| Evidence | Canonical location |
| --- | --- |
| Predefined methodology | [Experimental protocol](EXPERIMENTAL_PROTOCOL.md), [hypotheses](RESEARCH_HYPOTHESES.md) |
| Experimental source | [19e807a](https://github.com/Amirgz-83/TestQuality-Lab/tree/19e807acc8c589b916be9532873654184cb0beb1) |
| Raw evidence | [data/main/main-001](../data/main/main-001/), [pilot (separate)](../data/pilot/pilot-001/) |
| Analysis | [analysis/main-001](../analysis/main-001/), [method](STATISTICAL_ANALYSIS.md) |
| Scientific figures | [six SVG figures](../analysis/figures/main-001/), [validity assessment](SCIENTIFIC_VISUALIZATIONS.md) |
| Academic reading copy | [Statistical analysis PDF](https://drive.google.com/file/d/1R12pICFRccrF1wUxVMsNpYFQzem6L50N/view) |

The repository and Drive files may require permission. The repository is the source of record; the Drive mirror is a manually maintained documentation snapshot, not a full source-code or dataset backup.

## 2. Set up a review environment

For the original environment use Windows 10 and Python 3.12.2 (64-bit). Git and Python must be installed; the archived analysis and SVG generator use the Python standard library. The full development test suite additionally requires the pinned dependencies in `requirements-research.txt` (including Hypothesis 6.135.20, sortedcontainers 2.4.0, attrs 26.1.0 and coverage 7.13.3).

With authorized GitHub access, run these commands in a separate review directory using PowerShell. They are terminal commands, not a PowerShell script file. On a machine with an existing checkout and virtual environment, skip cloning and setup. The analysis reference is fixed to the milestone tag.

```powershell
git clone https://github.com/Amirgz-83/TestQuality-Lab.git TestQuality-Lab-review
cd TestQuality-Lab-review
git switch --detach v0.5.0
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -r requirements-research.txt
.\.venv\Scripts\python.exe -m pip check
```

Check that Python reports 3.12.2 if reproducing the original environment. Do not use a different interpreter and claim identical experimental conditions. No GPU, WSL or cloud service is needed. Do not share repository credentials or authentication tokens.

## 3. Validate the archived dataset and behavior

Run from the repository root. Use a new output filename outside the repository (the examples assume this filename does not already exist). The archive command wraps the original files without changing their contents; its ZIP container metadata need not match the originally uploaded ZIP.

```powershell
.\.venv\Scripts\python.exe -m zipfile -c "..\tql-review-main-001.zip" "data\main\main-001"
.\.venv\Scripts\python.exe scripts\validate_main.py "..\tql-review-main-001.zip"
```

Do **not** use `--archive-evidence` on an already populated repository. The audit verifies the original completion manifest, suite/mutant structure, frozen inputs, independent oracle agreement and recorded mismatch indices. Expected output: `MAIN EVIDENCE AUDIT: PASSED`.

| Audit checkpoint | Expected result |
| --- | ---: |
| Payload hashes | 15/15 |
| Frozen suites | 81 |
| Distinct selected mutants | 65 |
| Suite-mutant pairs | 1,755 |
| Baseline input occurrences | 2,295 |
| Mutant input occurrences | 49,725 |
| Timing samples | 405 |
| Killed / survived pairs | 1,014 / 741 |
| Unresolved pairs | 0 |

The SHA-256 of the original `data/main/main-001/completion.json` is `55905c6d110a60e132c47976375017b194e0472786163b77fdd175935d88b6f4`. Raw data are byte-sensitive and protected by the repository's `data/main/.gitattributes`; do not edit, normalize or rewrite them.

## 4. Regenerate the analysis and figures

Use new output directories outside the repository. If either exists, choose a different name; the programs intentionally reject existing directories.

```powershell
.\.venv\Scripts\python.exe scripts\analyze_results.py --output "..\tql-review-analysis-001"
.\.venv\Scripts\python.exe scripts\plot_results.py --output "..\tql-review-figures-001"
```

Expected: `STATISTICAL ANALYSIS COMPLETE` and `SCIENTIFIC FIGURES GENERATED`. Compare the regenerated `hypothesis_evaluation.json` and seven CSV tables with the tracked `analysis/main-001/` directory. Compare the regenerated `manifest.json` with `analysis/figures/main-001/manifest.json`; the six SVG hashes should match when the rendering and numeric environment agree. Minor floating-point representation differences should be investigated and reported, not silently suppressed. Git may change line endings of tracked derived text on Windows. The manifest describes the generated LF SVG bytes; compare regenerated bytes to the recorded hashes rather than assuming every checkout has the same line endings.

Expected scientific checkpoints:

| Metric | Result |
| --- | ---: |
| Example mean suite mutation score | 33.80% |
| Boundary mean suite mutation score | 79.99% |
| Property mean suite mutation score | 64.80% |
| H1: median module branch-coverage Spearman rho | 0.6766080106446328 |
| H2: eligible pairs meeting 10 pp threshold | 40 / 45 |
| H2: same-seed subset meeting threshold | 12 / 16 |
| H2: same-seed identical-covered-element subset | 2 / 5 |
| H3: median matched property-minus-example contrast | +24 pp |

Here pp means percentage points. All three predefined descriptive criteria are met. No significance tests or universal claims are implied. Mean suite scores weight each suite equally; the pooled kill proportion instead weights individual pairs. Nested budgets and shared mutants make observations dependent.

## 5. Run the development and regression tests

```powershell
.\.venv\Scripts\python.exe scripts\verify-development.py
```

At `v0.5.0`, the recorded local baseline is 93 development tests plus 9 smoke/regression tests, all passing. The runner also checks the 81-condition input matrix. See [GitHub Actions](https://github.com/Amirgz-83/TestQuality-Lab/actions) for the CI record. Test success does not prove the absence of software defects or replace the data audit.

## 6. Optional: collect a separate new campaign

Not needed to reproduce the reported statistics. The main controller requires a clean `main` branch synchronized with `origin/main`, Windows, Python 3.12.2, pinned dependencies, and the original protocol and implementation fingerprints. A detached milestone checkout is not accepted by that controller. Only use an authorized clean checkout meeting these requirements, and choose a new directory outside it:

```powershell
.\.venv\Scripts\python.exe experiments\run_main.py --output "..\tql-new-campaign-001"
```

The configuration has three modules, three strategies, seeds 101/202/303, nested budgets 10/25/50, selection and execution-order seed 4242, a five-second pair timeout, one baseline warm-up and five timing repetitions. Preserve any failure records. New runs record their own source revision, timestamps, hardware and timings; byte-for-byte identity with the old evidence is not expected. The archived-data validator and analysis are intentionally specialized to `main-001`; do not assume a new campaign passes their recorded-data checks.

## 7. Documentation mirror and academic review

Export from a clean `main` branch synchronized with GitHub (not the detached review checkout):

```powershell
.\.venv\Scripts\python.exe scripts\export_docs.py
```

Upload the ZIP and checksum file to [Repository Mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp). Download the ZIP itself and verify the copy using `scripts/export_docs.py --verify-copy LOCAL_ZIP DOWNLOADED_ZIP` with the two real file paths. Keep old milestone archives. The exporter covers selected root documentation and `docs/` files; the raw data, code and generated figures under `analysis/` remain in GitHub.

For academic review, give authorized readers access to the tagged repository and the relevant Drive PDFs. Explain the benchmark contracts, AST mutation operators, oracle design, coverage-count versus element-identity distinction, and the reason the conclusions are descriptive. Report actual contributions accurately and follow the receiving institution's disclosure policies. This is an independent research portfolio artifact, not a peer-reviewed publication.
