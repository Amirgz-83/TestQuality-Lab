# Isolated Mutation Execution and Outcome Classification

Author: Amirhossein Goudarzi  
Project: TestQuality Lab (TQL-001)  
Research field: Empirical Software Engineering  
Date: 2026-12-14  
Status: Engineering verification; pre-pilot

## Purpose

The runner complements the first-order AST generator with a bounded execution protocol. It compares each candidate against frozen, specification-derived expected outcomes. This separates candidate construction from behavioral evaluation and supports the traceability of later mutation-score calculations.

## Execution contract

The public functions in `src/testquality_lab/mutation_runner.py` are `evaluate_source`, `require_baseline`, and `run_mutant`. The last function checks both the normalized original-source fingerprint and the candidate AST fingerprint. Only eligible, materialized candidates are accepted. The orchestrator must call `require_baseline` for each suite before any candidate evaluation. A failed baseline prevents interpretation of that suite. The worker uses the designated public entry point for each benchmark module and evaluates every frozen case once. It does not stop at the first mismatch. The parent validates frozen expected outcomes against the independent reference oracle and compares results with type-sensitive JSON encoding; `True` and `1` are not interchangeable.

A fresh subprocess runs in a temporary working directory, using the same Python interpreter and isolated mode (`-I`). The original tracked files are not rewritten. The worker executes only trusted, self-contained benchmark source and does not provide a security sandbox for arbitrary code. The default subprocess timeout is five seconds, including worker startup, pending pilot validation. The reported duration is an elapsed runner measurement (including process overhead), not the baseline runtime metric of the main study.

## Outcome semantics

| Outcome | Meaning |
| --- | --- |
| KILLED | At least one specification mismatch in a completed run. Unexpected target exceptions or return types count as mismatches. |
| SURVIVED | Every case matches the expected outcome in a completed run. For original-source checks this indicates baseline agreement only. |
| INVALID | Source cannot be compiled in the low-level evaluator; construction-invalid candidates are excluded before campaign execution. |
| TIMEOUT | The subprocess fails to finish within the configured limit. |
| ERROR | Process launch, target loading, or response protocol fails. |

An expected contract exception matches only the exact built-in exception type. A worker that fails to return a complete valid response cannot establish a killed or surviving result. Partial invocation counts are not inferred for TIMEOUT or ERROR; they are represented as missing. A suite that times out after an earlier mismatch is still TIMEOUT under this complete-run protocol. The campaign orchestrator will apply the one controlled infrastructure retry and common-evaluable-mutant rules specified in `EXPERIMENTAL_PROTOCOL.md`. Equivalent mutants require separate documented review, not an execution status inferred from survival. No mutation score is computed by this component.

## Verification and reproduction

From the repository root with the research environment active:

```sh
python scripts/verify-development.py
python scripts/verify_mutation_runner.py
```

The 12 new development tests cover original baseline behavior, a known detected and undetected boundary mutation, full execution count, return-type distinctions, target exceptions, load failure, timeout, invalid syntax, malformed frozen expectations, baseline rejection, fingerprint validation and source preservation. The diagnostic uses small hand-selected engineering fixtures only; it does not run the pilot seed or the main experimental campaign. The resulting examples are not included in empirical mutation scores.

## Limitations and next steps

The runner assumes deterministic, trusted benchmark functions and scalar JSON input arguments. Process isolation reduces state leakage between suites but does not prove full isolation from the operating system. Startup overhead and timeouts may differ by platform. Coverage, uninstrumented baseline timing, frozen experiment storage, retry policy orchestration and pilot validation remain separate activities. Main results have not been collected. The primary repository preserves technical evidence; the Google Drive portfolio will include a milestone report derived from verified results and linked to a source revision.
