# Main Experimental Campaign: Execution and Data Management

Author: Amirhossein Goudarzi  
Project: TestQuality Lab (TQL-001)  
Status: Pre-execution plan; no main findings reported.

## Design and provenance

The predefined [experimental protocol](EXPERIMENTAL_PROTOCOL.md) governs the
main study. Pilot evidence is separate in `data/pilot/pilot-001/` and is not
used to select mutants, tune input strategies, or modify hypotheses. The
controller follows the three-module, three-strategy, three-seed, three-budget
factorial design (81 conditions). Seeds are 101, 202 and 303; input budgets are
10, 25 and 50. Mutation selection uses seed 4242 and the protocol cap of 30
eligible mutants per module. The previously verified populations are 25, 27,
and 13, respectively. The controller stops on unexpected population changes
rather than silently revising the design. No equivalent mutants are excluded
without a documented justification; possible equivalents remain a limitation.

The expected main dataset comprises 1,755 suite-mutant pairs and 49,725 target
invocations if all pairs complete without retries or interrupted executions.
These are design targets, not observations. The 81 nested, matched suites and
shared mutant outcomes are statistically dependent.

## Execution and reproducibility

Python 3.12.2 on the primary Windows computer is required, with the four
existing pinned dependencies. No new packages or paid cloud services are
needed. CI verifies the controller but never launches the primary experiment.
The clean local commit must match the fetched remote main branch. The protocol
and previously verified implementation files are checked using SHA256 after
normalizing CRLF to LF; actual source-file byte hashes are also recorded.
CPU model, logical CPU count, physical memory, OS and Python version are
captured without recording serial numbers or hostnames.

The execution order seed is fixed to 4242 before the main run. Separate
reproducible shuffles determine preparation, baseline, and suite-mutant order.
All candidate manifests and prepared inputs are persisted before measuring
baseline outcomes, and all baseline suites must pass before mutant execution.
The persisted suites are read back for execution. All strategies use the same
specification-derived oracle and module-specific mutant pool. Duplicate inputs
count toward the budget. Prefixes are checked using type-sensitive canonical
JSON. Each budget is prepared independently with the same seed, then checked
against the corresponding 50-case prefix. Preparation duration therefore
measures the actual existing preparation implementation for that budget;
Hypothesis deliberately generates 50 cases before slicing, so preparation cost
is not interpreted as a per-case constant or independent repetition.

Coverage.py records separate line and branch counts and element identities on
the original module (including module loading). Runtime excludes coverage,
module loading and oracle evaluation, but includes the outcome adapter and loop.
One warm-up and five timed runs are performed. Their median is reported;
technical repetitions are not independent observations. Mutation execution uses
subprocess isolation (not a security sandbox), a five-second timeout, and one
retry only after infrastructure ERROR. Both attempts are retained. The primary
mutation score is K/(K+S) on the common evaluable population across all 27 suites
in a module. A zero denominator remains missing. Timeout/error exclusions and
raw attempts are retained for later sensitivity analysis. Surviving mutants are
not automatically equivalent.

## Run and review

From the repository root, after controller review, commit, push and green CI:

```text
python experiments/run_main.py --output <new-directory-outside-repository>
```

The output directory must not exist. Failed or interrupted runs are retained;
there is no automatic restart or overwrite. `completion.json` indicates a
complete campaign requiring review, not automatic scientific acceptance.
Keep the computer awake and minimize unrelated CPU-intensive activity.

The protocol tables `suites.csv`, `coverage.csv`, `mutants.csv`,
`mutation_results.csv`, `timing.csv`, `inputs.jsonl`, and `environment.json` are
provided, alongside full frozen suites, manifests with source text, baseline
measurements, append-only progress records, attempt-level outcomes, summary
scores, common-set exclusions, execution order and SHA256 checksums.
Raw data and derived statistical analysis must remain separate. After review,
archive raw files in GitHub with byte-preserving attributes. Place the academic
PDF and figures in Google Drive, linking the precise evidence commit in both
locations. Statistical analysis follows the predefined hypotheses, including
module-level Spearman associations, matched coverage and budget comparisons,
matched strategy effects, and timeout sensitivity. No main conclusions are
reported until the actual data are verified.
