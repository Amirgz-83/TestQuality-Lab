# Project Status

Author: Amirhossein Goudarzi
Project: TestQuality Lab
Project ID: TQL-001
Start date: 2026-12-14
Version: 0.3.0
Current phase: Experimental Evaluation
Progress: 16/31 tasks (51.6%)

## Completed Phases

### Phase 0 - Initialization

- System assessment
- Local development environment
- GitHub repository setup
- Google Drive workspace setup
- Versioned documentation export

### Phase 1 - Research Design

- TASK-006: Preliminary literature review
- TASK-007: Research proposal
- TASK-008: Research questions
- TASK-009: Research hypotheses
- TASK-010: Pre-pilot experimental protocol

## Current Phase

Phase 3 - Experimental Evaluation

## Upcoming Tasks

- TASK-011: Software architecture
- TASK-012: Core modules
- TASK-013: Unit tests
- TASK-014: Boundary tests
- TASK-015: Property-based tests
- TASK-016: Continuous integration

Mutation engine development and pilot validation
will be integrated into the implementation and
experimental evaluation workflow.

## Academic Identity

- Author: Amirhossein Goudarzi
- Research area: Empirical Software Engineering
- Documentation language: English
- Citation metadata: CITATION.cff

## Research Design

- Three benchmark modules
- Three input generation strategies
- Three input-budget levels
- Three predefined seed blocks
- 81 planned baseline evaluations
- Up to 30 eligible mutants per module
- Shared specification-derived test oracles
- Proposed AST-based mutation engine

## Repository

https://github.com/Amirgz-83/TestQuality-Lab

## Project Management

https://github.com/users/Amirgz-83/projects/2

## Documentation Workflow

- GitHub is the primary repository.
- Google Drive stores versioned snapshots.
- PowerShell automates documentation export.
- SHA256 checks support integrity verification.
- Google Drive uploads remain manual.
- Live synchronization is unavailable.
- The previous uploaded snapshot is version 0.1.0.
- Version 0.2.0 snapshot uploaded; downloaded-copy checksum verification pending.

## Known Limitations

- Google Cloud and Drive Desktop access failed.
- Full-text literature review remains pending.
- Mutation engine implementation remains pending.
- Pilot validation remains pending.
- The benchmark has limited external validity.

## Research Status

Research design documentation is complete.

The protocol remains subject to pilot validation.

No main experimental data have been collected.
No empirical findings have been established.


## Implementation Progress

- TASK-011: Software architecture documented.
- Three functional contracts specified.
- Component responsibilities and interfaces defined.
- Independent test oracle design specified.
- Academic research design brief prepared.
- Architecture implementation and validation remain pending.
- TASK-012: Core benchmark modules implemented.

- Three deterministic benchmark modules implemented.
- Package metadata defined in pyproject.toml.
- Preliminary smoke tests passed in the local environment.
- Functional contract traceability documented.
- Boundary-focused and property-based research inputs remain pending.
- No main experimental data collected.
- TASK-013: Unit testing and independent reference oracles implemented.

- Three specification-derived reference oracles implemented.
- Forty independently specified contract fixtures documented.
- Fifteen new development test methods passed locally.
- Nine existing regression test methods passed locally.
- Expected outcome serialization defined.
- Development tests remain separate from experimental input suites.
- No main experimental results available.
- TASK-014: Boundary-value testing and input catalogs implemented.

- Six predefined input catalogs implemented.
- 194 conventional example catalog entries.
- 214 boundary-focused catalog entries.
- 408 total entries across the six catalogs.
- 54 hand-specified boundary fixtures verified.
- Deterministic seed-based input selection implemented.
- Nested input budgets of 10, 25, and 50 verified.
- Ten new development test methods passed locally.
- All 34 development and regression test methods passed.
- 54 catalog-based suite conditions prepared for future evaluation.
- Property-based input generation implemented and verified.
- No main experimental results available.
- TASK-015: Property-based input generation implemented.

- Hypothesis 6.135.20 configured.
- Research dependency versions pinned.
- Eight additional development test methods passed locally.
- All 42 development and regression test methods passed.
- Three input-selection strategies verified.
- All 81 planned input suite conditions verified.
- Equal and nested input budgets confirmed.
- Main mutation experiments remain pending.
- TASK-016: Continuous integration verified locally and on GitHub.


## Implementation Milestone - v0.3.0

- TASK-011 to TASK-016 completed.
- Three benchmark modules implemented.
- Three reference oracles implemented.
- Three input-selection strategies implemented.
- All 42 development and regression test methods passed locally.
- All 81 experimental input suite conditions verified.
- Research dependency versions pinned.
- GitHub Actions run #1 completed successfully.
- Verified implementation revision: 1e55c03.
- GitHub Actions run duration: 24 seconds.
- Hosted execution success observed in the run listing.
- Detailed hosted logs were not independently inspected.
- Academic implementation report prepared.
- Version 0.3.0 documentation snapshot upload pending.

## Next Research Activities

- AST-based mutation engine development.
- Mutation operator and runner validation.
- Frozen experimental input persistence.
- Coverage and runtime measurement infrastructure.
- Pilot experimental evaluation.

No main experimental data have been collected.
No mutation detection findings have been established.


## Experimental Infrastructure Progress

### TASK-017 - Mutation Engine Development

- First-order AST mutation generator implemented.
- Five mutation operator categories supported.
- Stable mutant identifiers and source fingerprints implemented.
- Structural deduplication and compilation validation implemented.
- Deterministic candidate selection implemented.
- Nine new mutation engine verification tests passed locally.
- Original benchmark sources preserved.
- Candidate inspection and manifest export available.
- Candidate generation does not constitute a mutation experiment.
- Isolated mutant execution and outcome classification remain pending.
- Mutation testing checklist acceptance remains pending.
- No main experimental findings have been established.

Next activity: Mutation execution and validation.

## Python-first automation migration (ADR-001)

- Documentation export and checksum comparison moved to Python.
- Six integration tests added to the development verification suite.
- Legacy exporter retired from the main development branch after local verification; prior tags retain it.
- Google Drive uploads remain manual; snapshot integrity is verified by comparing the downloaded file.
- Migration does not change the main research checklist (16/31).
- Mutation candidate generation completed; isolated execution and classification remain pending.

### TASK-017 - Mutation execution runner (engineering verification)

- Bounded subprocess runner and structured outcome classification implemented.
- Twelve additional development tests passed locally after installation.
- Known detected and undetected boundary mutation fixtures verified.
- Original benchmark integrity verified.
- Research checklist remains 16/31 pending campaign infrastructure and confirmation of the original checklist entry.
- Coverage, runtime measurement, pilot and main experiments remain pending.
- Next activity: coverage and measurement infrastructure.

### Baseline measurement infrastructure

- Separate statement and branch coverage measurement implemented.
- One warm-up and five timed repetitions per suite implemented.
- Seven new measurement verification tests passed locally.
- Coverage.py 7.13.3 pinned.
- Pilot and main campaign orchestration remain pending.
- Main experimental data not collected.
- Next activity: campaign preparation and pilot evaluation.


## Pilot Study — pilot-001

- Evidence revision: 04b75c353ec42845d8f542cab0201a95148958f3.
- All 15 suite-mutant pairs completed; no unresolved outcomes.
- Three baseline suites passed; six payload hashes verified.
- Behavioral replay reproduced all 150 mutant calls.
- Pilot results accepted as feasibility evidence, not main findings.
- Raw pilot evidence: data/pilot/pilot-001/.
- Report: docs/PILOT_STUDY_REPORT.md.
- Main campaign controller and protocol validation remain pending.
- Official checklist count unchanged pending checklist reconciliation.

## Main Experiment 001 - Evidence Validation

- Main campaign completed at source revision 19e807a.
- 81 suites, 65 mutants, 1,755 pairs; zero unresolved outcomes.
- 15/15 data hashes and 49,725 mutant replay calls verified.
- Raw evidence and report prepared for version control; PDF linked in README.
- Formal hypothesis assessment and checklist reconciliation pending.
- No additional main run is required for the validated dataset.
