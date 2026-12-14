# TestQuality Lab

**Research design brief | Academic portfolio | Amirhossein Goudarzi (project owner)**

An Empirical Evaluation of Software Test Quality Using Code Coverage and Mutation Testing

Design baseline: v0.2.0 / 3ed7dd9a4d367f0fe6016244ce31eeb505021fcd

14 December 2026 | TQL-001 | Pre-pilot design; no experimental findings

## Research problem

Executing code is not the same as detecting incorrect behavior. This study examines how structural coverage, mutation detection and execution cost relate in a small, controlled Python benchmark. It is a portfolio research artifact, not a peer-reviewed publication or a claim of methodological novelty.

## Research questions

- RQ1: How are structural code coverage and mutation score associated within the benchmark?
- RQ2: Can suites with equal or similar coverage and comparable input budgets differ in mutation score?
- RQ3: How do example-based, boundary-value and property-based input generation compare in mutation detection and execution cost?

## Experimental design

Three deterministic modules (input validation, pricing and date/interval logic) are crossed with three input selection strategies, three budgets (10, 25 and 50 cases) and three seed blocks (101, 202 and 303). The target is 81 suite conditions and up to 30 eligible first-order mutants per module, or 2,430 main suite-mutant evaluations. These are planned counts, not results. Shared specification-derived oracles isolate input selection effects; this is not a full comparison of all aspects of property-based testing.

## Measurements and safeguards

Measure line and branch coverage, mutation score on a common evaluable mutant set, actual input counts and baseline runtime. Freeze inputs and mutant manifests before main evaluation; retain failures, exclusions and seeds. Validate the original implementation, oracle and proposed AST engine in a separate pilot. Use descriptive paired comparisons and module-level rank correlations; nested budgets and repeated runs are not independent observations.

<!-- pagebreak -->

## Academic positioning and limitations

The study is motivated by evidence that coverage alone is an incomplete indicator of test effectiveness [1], by research on the usefulness and limitations of mutants as fault-detection proxies [2, 3], and by empirical work on property-based testing in Python [4]. It does not assume reported effects will transfer to the proposed benchmark.

Three synthetic modules, a limited operator set, potentially equivalent mutants and dependent observations restrict inference. The preliminary review is not systematic. Full-text synthesis, implementation, pilot validation and the main experiment remain pending. No performance claims or empirical conclusions are made here.

## Evidence and reproducibility

GitHub holds the primary technical evidence: specifications, source code, experiment protocol, test suites, version history and, once collected, raw data and analysis scripts. Google Drive holds readable academic briefs, reports, lawful reference copies and versioned documentation archives. Uploads are manual; snapshots are identified by their Git commit and archive checksum.

Design baseline: https://github.com/Amirgz-83/TestQuality-Lab/tree/v0.2.0

Primary design records: docs/RESEARCH_PROPOSAL.md; docs/RESEARCH_QUESTIONS.md; docs/RESEARCH_HYPOTHESES.md; docs/EXPERIMENTAL_PROTOCOL.md. The Markdown source of this brief is intended for docs/RESEARCH_DESIGN_BRIEF.md in the next commit. This brief summarizes the design baseline; it is not a verbatim export of that release. Repository access is currently private.

## Selected references

[1] Inozemtseva, L., & Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness. ICSE. https://doi.org/10.1145/2568225.2568271

[2] Just, R., et al. (2014). Are mutants a valid substitute for real faults in software testing? FSE. https://doi.org/10.1145/2635868.2635929

[3] Papadakis, M., et al. (2018). Are mutation scores correlated with real fault detection? A large scale empirical study on the relationship between mutants and real faults. ICSE. https://doi.org/10.1145/3180155.3180183

[4] Ravi, S., & Coblenz, M. (2025). An empirical evaluation of property-based testing in Python. PACMPL, OOPSLA. https://doi.org/10.1145/3764068
