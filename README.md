# TestQuality Lab

## Current milestone: v0.5.0 — Statistical analysis

**Progress:** 25/31 tasks (80.6%). **Author:** Amirhossein Goudarzi.

The main campaign comprises 81 suites and 1,755 suite-mutant pairs. All three predefined descriptive hypothesis criteria are met; no significance claims are made. Boundary-value testing achieved the highest mean suite mutation score (79.99%), followed by property-based (64.80%) and example-based (33.80%) testing in this benchmark.

- [Reproducible statistical analysis](docs/STATISTICAL_ANALYSIS.md)
- [Scientific visualizations and validity assessment](docs/SCIENTIFIC_VISUALIZATIONS.md)
- [Hypothesis evaluation](analysis/main-001/hypothesis_evaluation.json)
- [Six SVG figures](analysis/figures/main-001/)
- [Academic statistical analysis PDF on Google Drive](https://drive.google.com/file/d/1R12pICFRccrF1wUxVMsNpYFQzem6L50N/view) — SHA256 of the provided local PDF: `c05f74ee5485f6624efbe3db569e227715d573d4a4de96d7e4ddcc82dc8d9bf4` (Drive permissions may be restricted).

GitHub is the canonical technical record; Drive contains readable reports and manually verified versioned documentation snapshots. Final academic report and reproduction guide remain pending.

## Milestone: v0.4.0 — Experimental evaluation complete

**Project author:** Amirhossein Goudarzi  
**Research ID:** TQL-001  
**Current phase:** Statistical Analysis  
**Checklist:** 21/31 tasks (67.7%). This milestone supersedes earlier progress statements below.

The validated main experiment (source revision `19e807a`, evidence commit `91ef390`) contains 81 suites, 65 mutants, and 1,755 suite-mutant pairs (1,014 killed; 741 survived; zero unresolved). All 15 payload hashes matched. The pilot remains separate from main results. See [main evidence](data/main/main-001/), [results and validation](docs/MAIN_EXPERIMENT_RESULTS.md), and the [academic PDF](https://drive.google.com/file/d/1kwd9lQMyNco67kaCywty7BmH7BxBGHKU/view). Hypothesis evaluation, full statistical analysis, and final academic documentation remain to be registered. This is an independent research project, not a peer-reviewed publication.

**An Empirical Evaluation of Software Test Quality
Using Code Coverage and Mutation Testing**

Author: Amirhossein Goudarzi

Research field: Empirical Software Engineering

Project ID: TQL-001

Version: 0.3.0

Status: Benchmark and input strategies verified; mutation engine and pilot pending.

## Abstract

TestQuality Lab is a small-scale empirical software
engineering project investigating the relationship
between structural code coverage, mutation detection
effectiveness, and execution cost.

The proposed study compares conventional example-based,
boundary-value, and property-based input generation
strategies within a controlled Python benchmark.

The research emphasizes transparent methodology,
reproducibility, documented experimental controls,
and cautious interpretation of empirical evidence.

## Research Motivation

High structural coverage does not necessarily imply
that a test suite can detect incorrect software behavior.

Mutation testing provides a complementary approach
for evaluating the effectiveness of software tests.

This project investigates these relationships within
a limited and reproducible experimental environment.

## Research Questions

- RQ1: What is the relationship between structural
  code coverage and mutation detection effectiveness?

- RQ2: Can test suites with identical or similar
  coverage exhibit different mutation detection
  capabilities?

- RQ3: How do testing strategies compare under
  controlled input budgets and execution costs?

## Proposed Methodology

- Three deterministic Python benchmark modules
- Three input generation strategies
- Input budgets of 10, 25, and 50 cases
- Three predefined seed blocks
- 81 planned baseline suite evaluations
- Up to 30 eligible mutants per module
- Specification-derived test oracles
- AST-based first-order mutation analysis
- Descriptive statistical evaluation

The primary comparison isolates input selection
effects using shared test oracles.

The final experimental design remains subject
to implementation and pilot validation.

## Academic Documentation

| Document | Description |
| --- | --- |
| [Literature Review](docs/LITERATURE_REVIEW.md) | Preliminary scientific background |
| [Academic References](docs/REFERENCES.md) | Research publications and DOI references |
| [Research Proposal](docs/RESEARCH_PROPOSAL.md) | Research objectives and methodology |
| [Research Questions](docs/RESEARCH_QUESTIONS.md) | Operational definitions and evaluation criteria |
| [Research Hypotheses](docs/RESEARCH_HYPOTHESES.md) | Predefined predictions and practical thresholds |
| [Experimental Protocol](docs/EXPERIMENTAL_PROTOCOL.md) | Experimental procedures and reproducibility framework |

## Research Roadmap

- [x] Phase 0 - Initialization
- [x] Phase 1 - Research design documentation
- [x] Phase 2 - Implementation
- [ ] Phase 3 - Experimental evaluation
- [ ] Phase 4 - Statistical analysis
- [ ] Phase 5 - Final research documentation

Detailed progress is available in:

- [Project Checklist](CHECKLIST.md)
- [Project Status](PROJECT_STATUS.md)
- [Changelog](CHANGELOG.md)

## Development Environment

- Python 3.12.2
- Windows x64
- Git
- Visual Studio Code
- Dedicated Python virtual environment

Planned research tools include Coverage.py,
Hypothesis, Pytest, and a lightweight AST-based
mutation testing engine.

## Reproducibility

The completed research artifact will preserve
functional specifications, source code, prepared
test inputs, mutant manifests, dependency versions,
raw experimental data, and analysis scripts.

## Citation

Citation metadata is available in
[CITATION.cff](CITATION.cff).

## Research Status and Limitations

This repository currently contains the implemented core benchmark and the proposed
research design and academic documentation.

Further implementation and pilot validation remain pending.

The preliminary literature review is not a
systematic literature review.

No main experimental data have been collected.
No empirical conclusions have been established.

This project is an academic portfolio research
artifact, not a peer-reviewed publication.

## Contact and Project Profile

Amirhossein Goudarzi

GitHub: https://github.com/Amirgz-83


## Architecture and Academic Portfolio

- [Software Architecture](docs/SOFTWARE_ARCHITECTURE.md)
- [Research Design Brief](docs/RESEARCH_DESIGN_BRIEF.md)

The technical repository provides version-controlled
research evidence. Google Drive complements it with
readable academic documents and milestone snapshots.

The architecture is proposed and has not yet been
validated through implementation or experiments.


## Core Benchmark Implementation

The three deterministic Python benchmark modules
are available under src/testquality_lab/benchmark.

See [Core Modules](docs/CORE_MODULES.md) for
functional contract traceability and preliminary
engineering verification.

Development smoke checks are available in
tests/smoke_core.py. These checks are not part
of the main experimental dataset.


## Unit Testing and Reference Oracles

Independent specification-derived reference
implementations are available in:

src/testquality_lab/oracles.py

The development checks validate the benchmark
contracts and reference outcome representation.

The verification suite contains 15 contract
and oracle test methods, together with nine
previous smoke-test methods.

See [Unit Testing and Oracles](docs/UNIT_TESTING_AND_ORACLES.md)
for the design rationale, verification procedure,
requirements traceability, and limitations.

These development checks are not part of the
main experimental dataset.


## Boundary-Value Testing and Input Catalogs

The conventional example-based and boundary-focused
input selection strategies are implemented in:

src/testquality_lab/inputs.py

The six catalogs contain 408 entries in total.

Seed-based input preparation supports nested
budgets of 10, 25, and 50 cases.

A shared specification-derived oracle is used
to determine expected outcomes.

The development verification suite contains
34 test methods, including ten new boundary
and input preparation checks.

See [Boundary-Value Testing](docs/BOUNDARY_VALUE_TESTING.md)
for the methodological rationale, catalog definitions,
requirements traceability, and research limitations.

These verification checks do not constitute
main experimental mutation testing results.


## Property-Based Input Generation

The third research input-selection strategy uses
Hypothesis with fixed dependency versions and
documented seed-based generation.

Implementation:

src/testquality_lab/property_inputs.py

The complete planned input matrix contains
81 suite conditions across three benchmark
modules, three strategies, three input budgets,
and three seed blocks.

The development verification suite now contains
42 test methods.

See [Property-Based Testing](docs/PROPERTY_BASED_TESTING.md)
for generation rules, reproducibility controls,
verification procedures, and methodological
limitations.

Input preparation and development verification
are not main experimental mutation results.


## Automated Verification and Academic Portfolio

The implementation milestone includes three benchmark
modules, three reference oracles, and three verified
input-selection strategies.

Development verification:

- 42 successful local test methods.
- 81 verified input suite conditions.
- Successful GitHub Actions run #1.
- Verified implementation revision: 1e55c03.

### Academic Report

Author: Amirhossein Goudarzi

- [Implementation and Verification Report - Markdown](docs/IMPLEMENTATION_VERIFICATION_REPORT.md)
- [Implementation and Verification Report - PDF on Google Drive](https://drive.google.com/file/d/13FNDB1uEYhRRQdTEIC2OF6AJeBSWjUIX/view)
- [Continuous Integration](docs/CONTINUOUS_INTEGRATION.md)
- [GitHub Actions](https://github.com/Amirgz-83/TestQuality-Lab/actions)
- [Documentation Mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp)

PDF SHA256:

941AB5E1ABE1351FF1C2CC38E0C4DE1C619B92460C5A911EFBA8F01EDA4DCE72

GitHub preserves the technical evidence and version
history. Google Drive provides complementary academic
reports and versioned documentation snapshots.

Restricted links require authorized access.

Development verification is not evidence of the
comparative effectiveness of testing strategies.
Main mutation experiments remain pending.


## AST-Based Mutation Engine

TestQuality Lab includes a lightweight first-order
mutation generator implemented using Python AST.

Implementation:

src/testquality_lab/mutation_engine.py

The generator supports five mutation operator
categories, stable identifiers, structural
deduplication, compilation validation, and
deterministic candidate selection.

Candidate generation can be inspected with:

    python scripts/inspect-mutants.py

See [Mutation Engine](docs/MUTATION_ENGINE.md)
for the operator specification, design rationale,
verification procedures, and research limitations.

The mutation execution runner and pilot study
remain pending. Candidate counts are not mutation
scores or empirical research conclusions.

## Python-first documentation automation

The documentation exporter is implemented in Python and tested with disposable Git repositories. From the repository root, with the research environment active:

```sh
python scripts/export_docs.py
```

The exporter checks the committed revision against the remote main branch and produces a versioned ZIP and SHA-256 sidecar. Upload both files manually to the [Google Drive Repository Mirror](https://drive.google.com/drive/folders/16ZytHp3xCz57KZtm0RHYiDbnmTTQbOwp), then compare the downloaded copy using `python scripts/export_docs.py --verify-copy LOCAL_ZIP DOWNLOADED_ZIP` (replace the placeholders with actual paths).

See [ADR-001](docs/adr/ADR-001-PYTHON-AUTOMATION.md) for the design decision and limitations. Earlier release tags retain the legacy automation. Live Drive synchronization is not provided.

## Isolated mutation execution

The mutation runner executes frozen suites in separate bounded Python processes and classifies completed behavior against shared reference oracles. See [Mutation Execution](docs/MUTATION_EXECUTION.md) for the protocol, limitations and verification commands.

    python scripts/verify_mutation_runner.py

Engineering fixtures are not pilot or main experimental results. Coverage, timing and campaign orchestration remain pending.

## Baseline measurement

See [Baseline Measurement](docs/BASELINE_MEASUREMENT.md) for separate statement coverage, branch coverage and uninstrumented suite timing. Engineering verification: `python scripts/verify_measurement.py`. Main data collection remains pending.


## Pilot Study — pilot-001

A protocol-aligned feasibility pilot completed all 15 suite-mutant pairs
with no unresolved outcomes. These observations are not main-study findings.

- [Pilot Study Report (Markdown)](docs/PILOT_STUDY_REPORT.md)
- [Pilot Study Report (PDF on Google Drive)](https://drive.google.com/file/d/1Y8VrenFgkJuEbo1ooo_MLR9Gcpx77r9b/view)
- [Raw pilot evidence](data/pilot/pilot-001/)
- [Experiment source revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/04b75c353ec42845d8f542cab0201a95148958f3)

PDF SHA256: `d066baace9be2e8a8f740e407ce7f17c9e397ff1dede1f42d7a60a24912f5a75`

The PDF requires authorized Drive access.

## Main Experiment 001 - Validated Evidence

- [Raw main experiment dataset](data/main/main-001/)
- [Main experiment results and data validation](docs/MAIN_EXPERIMENT_RESULTS.md)
- [Academic PDF on Google Drive](https://drive.google.com/file/d/1kwd9lQMyNco67kaCywty7BmH7BxBGHKU/view)
- [Reproduction source revision](https://github.com/Amirgz-83/TestQuality-Lab/tree/19e807acc8c589b916be9532873654184cb0beb1)
- Validation tool: `scripts/validate_main.py`.
- PDF SHA256: `c588a73451bdef491137497841995bf8e64b449a0e8dfef07cc98f2cca7884d7`.
- Original evidence ZIP SHA256: `b57db086e8f9844986fc2b4571888bf40b554bc5c35e2526ee162b2b051aae05`.

All 81 suites and 1,755 suite-mutant pairs completed; 1,014 killed and 741 survived. All 15 data hashes and 49,725 behavioral replay calls matched. Pilot data remain separate. These are descriptive results; formal hypothesis assessment is pending.
