# Continuous Integration and Automated Verification

Author: Amirhossein Goudarzi

Project: TestQuality Lab
Project ID: TQL-001
Research field: Empirical Software Engineering
Date: 2026-12-14
Document version: 1.0

## Abstract

The project introduces a continuous integration
workflow to support automated software verification,
dependency consistency, regression detection, and
reproducible research input preparation.

## 1. Verification Architecture

GitHub Actions provides an independent execution
environment for development verification.

The workflow is triggered by pushes to the main
branch, pull requests targeting main, and manual
workflow execution.

The workflow uses read-only repository permissions
and does not require additional cloud credentials.

## 2. Dependency Management

The research dependencies are explicitly pinned:

- Hypothesis 6.135.20
- SortedContainers 2.4.0
- Attrs 26.1.0

The verification runner checks installed versions
and package compatibility.

Action dependencies reference specific Git commits.

## 3. Verification Scope

The development verification procedure includes:

- Functional contract tests
- Independent reference oracle tests
- Boundary-value tests
- Input preparation tests
- Property-based verification
- Core regression tests
- Experimental input-budget verification
- Nested input sequence verification

The current expected development suite comprises
42 test methods.

The experimental design contains 81 input
suite conditions.

## 4. Execution Environments

Primary research environment:

Windows 10, Python 3.12.2.

Independent CI environment:

Ubuntu 24.04, Python 3.12.

The actual Python patch version and platform are
recorded during verification.

CI execution is used to assess portability and
software consistency, not to collect the primary
runtime measurements for the research study.

## 5. Reproduction Instructions

From the repository root:

    python -m pip install -r requirements-research.txt
    python scripts/verify-development.py

The same verification runner is used locally
and in the automated workflow.

## 6. Evidence and Traceability

GitHub Actions preserves workflow status,
execution logs, and source revision information.

Academic milestone reports in Google Drive
will reference the relevant Git commit and
verified workflow execution.

GitHub remains the authoritative technical
repository. Google Drive provides complementary
academic presentation and documentation.

## 7. Limitations

Passing development tests does not establish
the absence of all software defects.

Cross-platform verification does not replace
controlled experimental measurements.

The main mutation engine, mutation campaigns,
and statistical analysis remain pending.

## 8. Acceptance Criteria

TASK-016 requires:

- Successful local verification.
- Successful GitHub Actions workflow execution.
- Verified dependency compatibility.
- Verified experimental input conditions.
- Recorded workflow evidence and commit identity.

## 9. Current Status

Workflow configuration prepared.

GitHub-hosted execution must be verified before
this milestone is classified as complete.

No main experimental findings are available.

## Technical References

https://docs.github.com/en/actions

https://github.com/actions/checkout

https://github.com/actions/setup-python
