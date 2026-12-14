# Pilot Campaign Controller and Evidence Protocol

- Project: TestQuality Lab (TQL-001)
- Project owner: Amirhossein Goudarzi
- Status: Pre-pilot implementation; main experiment not executed

## Scope and decision record

The pilot is an engineering and methodological feasibility check, not a hypothesis test. Following the limits in SOFTWARE_ARCHITECTURE.md, it uses seed 991, 10 input invocations per suite and five mutants in total. The allocation (2 validator, 2 pricing, 1 intervals) is a conservative implementation choice, not a statistical sample intended for inference. Each selected candidate is chosen deterministically from the provisional main pool with seed 4242, without observing outcomes. Nine baseline suites and 15 suite-mutant pairs are planned. No main seed (101, 202, 303) is used in the pilot. The complete EXPERIMENTAL_PROTOCOL.md should be reviewed against these choices before execution; it takes precedence over this implementation plan. No main campaign is enabled by this script.

## Evidence collection

Run on the primary Windows/Python 3.12.2 research environment with all four pinned dependencies. The controller checks the clean Git main branch and remote commit, generates and persists all nine ordered input suites and the candidate manifest before measurement, and uses the persisted input cases. All original baselines must pass before evaluating mutants. Coverage and uninstrumented runtime are recorded separately. The execution order is fixed and recorded. One retry is allowed for infrastructure ERROR only; both attempts remain in the JSONL file. TIMEOUT, INVALID and unresolved ERROR remain visible and do not count as behavioral mismatches. The five-second subprocess timeout is a provisional pilot setting. Surviving mutants are not automatically equivalent.

The descriptive pilot score uses the common set of selected mutants with completed KILLED/SURVIVED outcomes for all three strategies in the same module. Zero evaluable mutants yield an undefined score. No significance tests or strategy-superiority conclusions are appropriate for this pilot. The full main protocol, equivalence review, and analysis plan require confirmation before the main campaign.

## Reproduction and evidence

From the repository root, after committing and pushing the controller, run `python experiments/run_pilot.py`. It writes a fresh directory outside the repository named `TestQuality-Lab-Pilot/<commit-prefix>` by default. It never overwrites an existing run or commits data automatically. Review an incomplete run before rerunning with an explicitly different output directory. Files:

- `config.json`: phase, commit, source and protocol hashes, environment, settings, execution order.
- `frozen_suites.json`: cases, independent expected outcomes, actual unique input count.
- `mutant_manifest.json`: all candidates and their construction/selection metadata and materialized source, when available.
- `baseline_measurements.json`: statement and branch counts, timing repetitions, source fingerprints.
- `mutation_runs.jsonl`: one row per pair, retaining all execution attempts, counts, mismatch indices and diagnostics.
- `pilot_summary.csv`: per-suite descriptive mutation outcomes and common-set scores.
- `completion.json`: completion counts and hashes of evidence files; absence indicates an incomplete run. Completion is not scientific acceptance.

Review the data, timing dispersion, unresolved outcomes, and protocol before committing the pilot evidence and before freezing the main study. The input selection comparison uses a shared oracle and is limited to three synthetic modules. Pilot records must never be combined with the main experimental dataset.
