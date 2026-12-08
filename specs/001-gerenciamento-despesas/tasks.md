# Tasks: Gerenciamento de Despesas Pessoais

**Input**: Design documents from `/specs/001-gerenciamento-despesas/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `quickstart.md`

**Tests**: Automated tests are included because Constitution Principle IV requires them. Use only `unittest`.

**Organization**: Tasks are grouped by user story and trace to the acceptance criteria and data model.

## Phase 1: Setup

**Purpose**: Establish the package and standard-library test layout.

- [X] T001 Create the Python package entry point and package files in `src/despesas/__init__.py` and `src/despesas/__main__.py`.
- [X] T002 [P] Create the standard-library test package structure in `tests/__init__.py` and ensure test temporary directories are created beneath workspace-root `.tmp/tests/`.

## Phase 2: Foundational

**Purpose**: Implement shared domain validation and safe JSON persistence before story work.

- [X] T003 [P] Implement expense and inclusive period value types in `src/despesas/models.py`, following `data-model.md` for `Despesa.id`, `Despesa.amount`, `Despesa.description`, `Despesa.category`, `Despesa.date`, `Período.start_date`, and `Período.end_date`.
- [X] T004 [P] Implement parsing and validation for BRL amounts, descriptions, category labels, ISO calendar dates, and inclusive period bounds in `src/despesas/validation.py`, using `data-model.md` as the canonical definition for `Despesa.amount`, `Despesa.description`, `Despesa.category`, `Despesa.date`, `Período.start_date`, and `Período.end_date`.
- [X] T005 Implement JSON repository loading and same-directory temporary-file replacement in `src/despesas/repository.py`; use workspace-root `.data/despesas.json` as the default and preserve existing data on write failures.
- [X] T006 Add unit tests for field validation, date bounds, malformed JSON handling, and failed-save preservation in `tests/test_validation.py` and `tests/test_repository.py`, using temporary paths under workspace-root `.tmp/tests/`.

## Phase 3: User Story 1 - Registrar e consultar despesas (P1, MVP)

**Goal**: Register, list, and persist valid expenses with stable identifiers.

**Independent Test**: Register a valid expense, list it with all fields and its identifier, restart against the same temporary data path, and confirm it remains unchanged; invalid input leaves existing data intact.

### Tests

- [X] T007 [P] [US1] Add service tests for create/list behavior, unique identifiers, persistence across reload, and no mutation after rejected input in `tests/test_expense_service.py`, citing `data-model.md` definitions for `Despesa.id`, `Despesa.amount`, `Despesa.description`, `Despesa.category`, and `Despesa.date`.

### Implementation

- [X] T008 [US1] Implement expense creation and listing through the repository in `src/despesas/service.py`, mapping values to `Despesa.id`, `Despesa.amount`, `Despesa.description`, `Despesa.category`, and `Despesa.date` as defined in `data-model.md`.
- [X] T009 [US1] Implement CLI commands and human-readable expense listing in `src/despesas/cli.py`, showing the identifier and all required fields with amounts explicitly presented in BRL.
- [X] T010 [US1] Wire CLI entry-point dispatch, workspace-root `.data/despesas.json` default, and global `--data-file PATH` selection in `src/despesas/__main__.py`; resolve relative paths from the workspace root and reject paths outside it.
- [X] T011 [P] [US1] Add CLI tests for successful registration/listing, BRL amount presentation, understandable validation errors, and empty-list output in `tests/test_cli.py`.

## Phase 4: User Story 2 - Filtrar despesas e visualizar resumos (P2)

**Goal**: Filter by category and inclusive period and calculate BRL totals by category.

**Independent Test**: Load a known fixture, query category and date filters individually and together, and compare matching rows and total/category subtotals; verify empty results and normalized category matching.

### Tests

- [X] T012 [P] [US2] Add tests for inclusive date boundaries, combined filters, case/edge-space-insensitive category matching, zero-result response, and exact aggregation for large totals in `tests/test_expense_service.py`, using test files under `.tmp/tests/` and citing `data-model.md` definitions for `Despesa.amount`, `Despesa.category`, `Despesa.date`, `Período.start_date`, and `Período.end_date`.

### Implementation

- [X] T013 [US2] Implement category and inclusive-period filtering plus total and category subtotals in `src/despesas/service.py`; aggregate exact integer centavos derived from each validated Decimal tuple and format totals without context-limited addition or rounding, following `data-model.md` rules for `Despesa.amount`, `Despesa.category`, `Despesa.date`, `Período.start_date`, and `Período.end_date`.
- [X] T014 [US2] Add CLI filter and summary commands with clear empty-result output in `src/despesas/cli.py`.
- [X] T015 [P] [US2] Add CLI tests for combined filters, summary display, and zero-total empty summaries in `tests/test_cli.py`.

## Phase 5: User Story 3 - Corrigir e remover despesas (P3)

**Goal**: Edit only supplied fields or delete by stable identifier without disturbing other records.

**Independent Test**: Edit one field and verify remaining fields and identifier are unchanged; reject an invalid edit with no changes; delete one expense and verify other records remain; request a nonexistent identifier and verify a clear response.

### Tests

- [X] T016 [P] [US3] Add tests for partial edits, stable IDs, rejected edits without mutation, deletion isolation, and missing identifiers in `tests/test_expense_service.py`, citing `data-model.md` definitions for `Despesa.id`, `Despesa.amount`, `Despesa.description`, `Despesa.category`, and `Despesa.date`.

### Implementation

- [X] T017 [US3] Implement validated copy-then-save partial update and identifier-targeted deletion in `src/despesas/service.py`, applying `data-model.md` constraints for `Despesa.id`, `Despesa.amount`, `Despesa.description`, `Despesa.category`, and `Despesa.date`.
- [X] T018 [US3] Add edit and delete CLI commands, including clear not-found messages, in `src/despesas/cli.py`.
- [X] T019 [P] [US3] Add CLI tests for partial edits, invalid edit errors, delete isolation, and unknown identifiers in `tests/test_cli.py`.

## Phase 6: Polish and Cross-Cutting Concerns

**Purpose**: Validate the complete CLI workflow and review constitution compliance.

- [X] T020 Update command usage, default data location, `--data-file` selection, and workspace-local temporary-data instructions in `specs/001-gerenciamento-despesas/quickstart.md` to match the implemented CLI.
- [X] T021 Run the complete `unittest` suite and quickstart scenarios; resolve any failures in the corresponding `tests/` or `src/despesas/` files.
- [X] T022 Assign an independent reviewer who did not implement the feature to review `spec.md`, `plan.md`, implementation, and `.specify/memory/constitution.md`; the implementer MUST NOT perform this review. Record traceability, automated test coverage, explicit error handling, and data-integrity findings in `specs/001-gerenciamento-despesas/review.md`.

## Dependencies and Execution Order

- Setup tasks T001-T002 precede foundational work.
- T003 and T004 may proceed in parallel after setup. T005 depends on the package setup and model serialization shape. T006 follows the validation/repository behavior it exercises.
- All user stories depend on foundational tasks. US1 (P1) is the MVP. US2 and US3 reuse US1's service and CLI surfaces, so they follow US1 in this minimal design.
- T021 depends on all implementation and test tasks; T022 follows the integrated result.
- A `[P]` marker permits concurrency only among tasks in the same phase that have no dependency or shared-file conflict. It never authorizes running a task concurrently across phases when tasks share files or one depends on another; phase and dependency ordering always takes precedence.

## Parallel Opportunities

- T001 and T002 are independent.
- T003 and T004 can be developed in separate files. T006 starts after the validation and repository behaviors it tests are defined; its test files are separate from implementation files.
- Within each story, its service and CLI test files can be split between contributors when coordinating shared test-file edits; US2 and US3 service changes touch the same file and should be sequenced.
- No [P] marker is assigned to tasks that edit a file concurrently with another task. Cross-phase work remains sequential wherever a dependency or shared file exists, even if either task carries `[P]`.

## Suggested MVP

Complete T001-T011: shared model, validation, and repository foundation plus User Story 1. This delivers registration, listing, invalid-input handling, and persistence.

## Independent Test Criteria by Story

- **US1**: A created expense is listed with the correct stable identifier and fields before and after restart; invalid inputs leave stored records unchanged.
- **US2**: Filtered records respect normalized categories and inclusive date bounds; totals match a known fixture, including zero for empty results.
- **US3**: Partial edits preserve omitted fields and the identifier; invalid edits leave all saved values unchanged; deletion affects only the target; unknown IDs are reported.

## Format Validation

All 22 tasks use the required checkbox and sequential ID format, include exact file paths, use `[P]` only where work can be separated, and label all user-story tasks with `[US1]`, `[US2]`, or `[US3]`. T022 requires a reviewer independent from the implementer.
