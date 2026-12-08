# Implementation Plan: Gerenciamento de Despesas Pessoais

**Branch**: `001-gerenciamento-despesas` | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Summary

Implement a local, single-user Python command-line application for recording, listing, filtering, summarizing, editing, and deleting personal expenses. Use only the Python standard library, `decimal.Decimal` for BRL amounts, and a JSON file persisted through a validated temporary-file-and-replace operation so failed writes do not partially overwrite confirmed data.

## Technical Context

**Language/Version**: Python 3.10 or newer
**Primary Dependencies**: Python standard library only
**Storage**: JSON at workspace-root `.data/despesas.json` by default; CLI `--data-file PATH` selects another file, including isolated test data under `.tmp/tests/`
**Testing**: Automated tests using `unittest` and temporary directories created beneath workspace-root `.tmp/tests/`; required by constitution
**Target Platform**: Local CLI on Windows and POSIX, using `pathlib` for paths and OS file locks for writes
**Project Type**: Single-project CLI
**Performance Goals**: No quantitative performance target in the specification; support the single-user local dataset without introducing infrastructure
**Constraints**: Offline operation; no external dependencies or services; BRL only; explicit errors; atomic persistence; no external communication
**Scale/Scope**: One local user and their own expense history, with concurrent CLI writes coordinated per data file

## Constitution Check

| Principle | Plan application | Status |
|---|---|---|
| I. Python Standard Library Only | Python 3 and standard-library modules only, including `json`, `decimal`, `argparse`, `pathlib`, `tempfile`, and `unittest`. | PASS |
| II. Proportionate Simplicity | One CLI, a small domain/service layer, and a JSON repository; no framework, database server, or plugin system. | PASS |
| III. Verifiable Requirements | Stories map to implementation and automated `unittest` coverage of acceptance behavior. | PASS |
| IV. Relevant Automated Tests | Add automated unit/integration tests for validation, persistence, filtering, summaries, edits, deletion, and failures. | PASS |
| V. Explicit Failure and Data Integrity | Report actionable validation/storage errors; validate before mutation and persist by atomic replace, preserving prior valid data on failure. | PASS |
| Project Constraints | No network access, dependency installation, extensions/hooks, external files, policy changes, or automatic commits. | PASS |
| Delivery and Review | Include a final independent review task before approval. | PASS |

The implementation requires Python 3.10 or newer for union type annotations. The default data file is fixed at workspace-root `.data/despesas.json` to comply with the workspace boundary.

## Project Structure

### Documentation (this feature)

```text
specs/001-gerenciamento-despesas/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

### Source Code (repository root)

```text
src/
└── despesas/
    ├── __init__.py
    ├── __main__.py       # CLI entry point and command dispatch
    ├── cli.py            # Arguments, prompts, and human-readable output
    ├── models.py         # Expense and date-period domain values
    ├── validation.py     # Input parsing and field validation
    ├── service.py        # Expense operations, filtering, and summaries
    └── repository.py     # JSON load/save and atomic replacement
tests/
├── test_validation.py
├── test_repository.py
├── test_expense_service.py
└── test_cli.py
```

**Structure Decision**: A single Python package with a small CLI, service, validation, model, and persistence boundary keeps the solution testable without adding architectural layers beyond the feature's needs. Run from the repository root with `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH = (Join-Path (Get-Location) "src")`) so neither the application nor tests require package installation. Tests use only `unittest` and temporary directories beneath `.tmp/tests/`.

## Design Decisions

- Store money as decimal strings in JSON and parse with `Decimal`; reject non-finite, non-positive, or more-than-two-decimal input without rounding. For totals, convert validated values exactly to integer cents using the Decimal tuple (sign, digits, exponent), sum with arbitrary-precision integers, and format the result back to a decimal string. This avoids context-precision rounding for large totals or datasets.
- Treat the user-entered category as a display label; derive a comparison key by trimming edge whitespace and case-folding for filters and summaries.
- Require both valid bounds for a requested period filter and include both boundary dates.
- Give each expense a stable unique identifier that remains unchanged on edits.
- Apply edits to a copy of the existing expense, validate all supplied fields, then save once; a failed validation or write leaves the persisted version intact.
- For add, edit, and delete, acquire an interprocess lock on a persistent file next to the JSON file before reading. Keep the lock through atomic replacement so a waiting process reads the latest confirmed version.
- Write the full validated dataset to a temporary file in the same directory, flush it, and replace the canonical JSON file atomically. On load, report malformed data explicitly and do not silently overwrite it. Resolve `--data-file PATH` from the workspace root and reject paths outside the workspace; keep test files under `.tmp/tests/`.
- Keep CLI command syntax and exact data-file default path documented in `quickstart.md`; no external interface contract is needed for this local tool.

## Constitution Check (Post-Design)

The design remains within standard-library-only and offline constraints. Automated tests are part of the task plan; storage failures are surfaced, and writes replace the complete file only after successful serialization. No extension hooks or dependencies are introduced. **PASS**.

## Complexity Tracking

No constitution violations. No additional complexity is justified or introduced.
