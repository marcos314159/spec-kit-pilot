# Spec Kit Pilot — Agentic Development Workflow

> A case study in Spec-Driven Development using AI agents, independent review, and human oversight.

**Pilot completed** · **Python 3.10+** · **46 tests passing** · **No external application dependencies**

## Purpose

This repository is a pilot project within the [Agentic Development Workflow](https://github.com/marcos314159/agentic-dev-workflow) initiative, an experimental infrastructure for organizing AI-assisted development work through governance, bounded scope, verifiable evidence, and independent review.

The selected application was a command-line personal expense manager. Its scope is intentionally small: the main goal is to evaluate the software engineering process, from requirements through acceptance, rather than build a complete financial product.

In this pilot, the Foundation's governance and review practices were applied alongside [GitHub Spec Kit v1.4.4](https://github.com/github/spec-kit/tree/v1.4.4). Sessions were coordinated manually with Orca, using GitHub Copilot and Codex. Context was handed off through versioned artifacts. Automatic integration with the Foundation orchestrator and autonomous delegation between agents are not part of this deliverable.

## Development process

```mermaid
flowchart TD
    A["Constitution and requirements"] --> B["Specification and clarification"]
    B --> C["Technical plan and tasks"]
    C --> D["Consistency analysis"]
    D --> E["Implementation"]
    E --> F["Tests and evidence"]
    F --> G["Goldfish: independent review"]
    G --> H{"Blocking defects?"}
    H -->|Yes| I["Fixes and regression tests"]
    I --> F
    H -->|No| J["Converge: scope coverage"]
    J --> K["Pilot acceptance"]
```

| Role | Responsibility |
| --- | --- |
| Human operator | Defines goals, authorizes sensitive operations, coordinates sessions, and makes delivery decisions. |
| Planning | Turns intent into verifiable requirements, technical decisions, and traceable tasks. |
| Developer | Implements and fixes code, runs tests, and records evidence. |
| Goldfish | Evaluates the implementation in an independent session, forms an assessment before consulting the implementer's justifications, and checks for regressions. |
| Converge | Compares the final implementation against the defined scope without turning optional improvements into requirements. |

The process included switching models according to task difficulty and conducting additional review rounds after fixes. The work was not accepted merely because the existing tests passed.

## Results

| Metric | Final result |
| --- | ---: |
| Functional requirements | 15/15 |
| Implementable success criteria | 4/4 |
| Acceptance scenarios | 14/14 |
| Completed tasks | 22/22 |
| Constitutional principles | 5/5 |
| Automated tests | 46/46 |
| Actionable gaps in final convergence | 0 |

The final tests were run on Windows with CPython 3.13.7. The convergence metrics come from a static evaluation of the artifacts and implementation; they are not a code line-coverage measurement.

### What the independent review demonstrated

- Found lost updates in concurrent mutations, even while the initial test suite was passing.
- Detected a workspace-boundary violation introduced during lock implementation.
- Identified issues involving the presentation of extreme monetary values, JSON integrity, Unicode, and failure diagnostics.
- Verified fixes using synthetic data, injected failures, and regression tests.
- Confirmed the concurrency test's sensitivity by deliberately introducing a premature lock release in a disposable copy.

The history preserves the [initial implementation](https://github.com/marcos314159/spec-kit-pilot/commit/794d096), the [first correction round](https://github.com/marcos314159/spec-kit-pilot/commit/1cd352a), the [final fixes](https://github.com/marcos314159/spec-kit-pilot/commit/5910794), and the [independent acceptance](https://github.com/marcos314159/spec-kit-pilot/commit/22af932). The [final review](specs/001-gerenciamento-despesas/review.md) also records the findings that prevented earlier approvals.

## Demonstration application

A CLI for adding, listing, filtering, editing, and deleting expenses, as well as calculating totals and category subtotals.

- Python standard library only; no package installation required.
- Monetary values are validated with `Decimal` and aggregated as integer cents.
- Local JSON persistence with atomic replacement and an inter-process lock for mutations.
- Input validation and explicit error messages.
- Data and test files were restricted to the workspace in the verified scenarios.

### Run

Requires Python 3.10 or later. From the repository root, in PowerShell:

```powershell
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
python -B -m despesas --help

python -B -m despesas add --amount 12.30 --description "Coffee" --category "Food" --date 2026-12-08
python -B -m despesas list
python -B -m despesas summary
```

By default, data is stored in `.data/despesas.json`, which is not version-controlled. To use another file within the workspace, pass the global `--data-file PATH` option before the command.

Example automated test run:

```powershell
python -B -m unittest discover -s tests -v
```

See the [quickstart](specs/001-gerenciamento-despesas/quickstart.md) for the complete CLI contract and validation scenarios. Running the application and test suite does not require installing Spec Kit, Codex, Copilot, or Orca.

## Evidence and traceability

| Artifact | Contents |
| --- | --- |
| [Constitution](.specify/memory/constitution.md) | Principles, constraints, and review criteria. |
| [Specification](specs/001-gerenciamento-despesas/spec.md) | User stories, requirements, and acceptance criteria. |
| [Plan](specs/001-gerenciamento-despesas/plan.md) | Architecture and technical decisions. |
| [Data model](specs/001-gerenciamento-despesas/data-model.md) | Entities and validation rules. |
| [Tasks](specs/001-gerenciamento-despesas/tasks.md) | Implementation and acceptance checklist. |
| [Verification](specs/001-gerenciamento-despesas/verification.md) | Evidence produced by the implementer. |
| [Independent review](specs/001-gerenciamento-despesas/review.md) | Assessments, findings, reproductions, and limitations. |
| [Code](src/despesas/) and [tests](tests/) | Implementation and automated regression tests. |

## Repository structure

```text
.agents/skills/     # Spec Kit skills
.specify/           # Constitution, templates, and helper scripts
specs/              # Specification, plan, tasks, and evidence
src/despesas/       # Application code
tests/              # Automated tests
```

The Python and PowerShell files under `.specify/scripts/` are helper scripts distributed by Spec Kit and retained to preserve the pilot's context. They are not part of the application code.

## Limitations and next steps

This is an engineering pilot, not a production-ready financial application. The POSIX branch of the lock implementation and the Python 3.10 minimum version were not directly validated; path containment assumes a workspace controlled by the user. A simulated interruption during JSON replacement may leave a residual temporary file, although confirmed data remained intact in the test.

The next stage of the Agentic Development Workflow initiative is to automate coordination, delegation, handoff, and review cycles while preserving security constraints and human approval. This repository records the manual process validation that will serve as a reference for that evolution.

## Credits and third-party license

The skills, scripts, templates, and other artifacts distributed by GitHub Spec Kit come from version [v1.4.4](https://github.com/github/spec-kit/tree/v1.4.4), under the MIT License. The notice below applies to third-party material and does not establish a license for the rest of this repository.

<details>
<summary>GitHub Spec Kit MIT License</summary>

```text
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
