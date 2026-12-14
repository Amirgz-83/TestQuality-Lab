# Baseline Coverage and Runtime Measurement

Author: Amirhossein Goudarzi  
Project: TestQuality Lab (TQL-001)  
Status: Engineering infrastructure; pre-pilot

## Method

The original source is validated using the isolated baseline runner before measurement. Coverage.py 7.13.3 collects statement and branch data for exactly one benchmark source file, including module initialization. The original module is compiled using its real filename. Counts and executed/missing element identities are retained separately; the combined coverage percentage is not used. Undefined ratios are represented by null.

Runtime is collected separately using `perf_counter_ns`, one uninstrumented warm-up and five measured suite invocations. Input generation, reference oracle computation, source loading, subprocess startup and coverage instrumentation are excluded. Timing includes the Python loop and structured outcome adapter (including expected exceptions); it is a suite-level measure, not pure function latency. The median and every repetition are retained. Actual outputs are checked outside the timed interval. Source bytes are verified unchanged. The recorded SHA256 fingerprints exact file bytes, not the normalized AST source used by mutation identifiers.

The implementation assumes trusted deterministic local benchmark functions. Coverage/timing are in-process after an isolated successful baseline; this is not a sandbox. The pilot must assess timing noise, coverage semantics (including module initialization), and compatibility before main data collection. No timing comparisons across operating systems are planned for primary results.

## Reproduction

    python -m pip install -r requirements-research.txt
    python scripts/verify_measurement.py
    python scripts/verify-development.py

The engineering fixtures are not pilot or main data. Main inputs will be frozen and persisted by the campaign controller before measurement.

Reference: https://coverage.readthedocs.io/en/7.13.3/commands/cmd_json.html
