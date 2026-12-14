# ADR-001 — Python-first research automation

Project: TestQuality Lab (TQL-001)  
Project owner: Amirhossein Goudarzi  
Date: 2026-12-14  
Status: Accepted; platform verification recorded separately.

## Context

The research benchmark, test oracles, mutation generator and CI verification use Python. The initial documentation export used a Windows PowerShell script. A single automation language reduces platform-specific dependencies and enables automated tests of the publication workflow.

## Decision

Use Python 3.12 and standard-library modules for documentation export and integrity checks. Future experimental runners should use Python unless an external tool is justified. Shell commands remain appropriate for invoking tools. Retire the legacy exporter on the main branch after local verification; previous release tags and Git history remain unchanged.

The exporter requires Git, a clean main branch and a matching remote main revision at fetch time. It reads committed bytes rather than the working tree, includes the five root research metadata files and supported tracked documentation files under `docs/`, and excludes source, credentials and virtual environments by default. Review documentation before distribution; an allowlist does not guarantee that a document contains no sensitive information. The ZIP records the full source commit in its comment and is named by its abbreviated commit. A SHA-256 sidecar is produced. Conflicting existing exports are not overwritten. Repeated exports are tested in the same environment; byte identity across different compression library versions is not guaranteed.

## Usage

From the repository root with the research environment active:

```sh
python scripts/export_docs.py
python scripts/export_docs.py --verify-copy /path/to/local.zip /path/to/downloaded.zip
```

The default destination is the sibling `TestQuality-Lab-Exports` directory. An alternative directory outside the repository can be selected with `--output`.

## Portfolio integration

GitHub remains the source of record. Upload the generated ZIP and checksum sidecar manually to the restricted Google Drive Repository Mirror. Download the uploaded archive and compare it with the local export. Human-readable PDF reports remain separate, with links to their source revisions. No live Drive synchronization or remote file integrity verification is claimed by the exporter itself. Hash equality verifies file consistency, not authorship or research validity.

## Verification and consequences

Integration tests use disposable local Git repositories to exercise archive contents, checksums, repeat exports, dirty and unpushed state rejection, overwrite protection and downloaded-copy comparison. The existing development runner discovers these tests. The migration does not change the benchmark, mutation operators, input budgets or research hypotheses. A Python-first workflow is easier to test across platforms, but requires Git and a compatible Python environment. Previous PowerShell-based release snapshots remain valid and must not be rewritten.
