# Quickstart: Gerenciamento de Despesas Pessoais

## Prerequisites

- Python 3.10 or newer.
- Run commands from the repository root.
- No package installation, external dependencies, or network access are required.

## Run without installing the package

Expose the `src/` directory on the module search path for the current PowerShell session:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) "src")
python -m despesas --help
```

Run automated tests the same way:

```powershell
python -m unittest discover -s tests -v
```

Tests that need temporary data create and clean directories under workspace-root `.tmp/tests/` (create that parent directory if needed). Do not use the system temporary directory.

## Data file selection

Without an override, the application stores data at workspace-root `.data/despesas.json`. The global option `--data-file PATH`, placed before the command, selects a different JSON file. Relative paths resolve from the workspace root, and paths outside the workspace are rejected. Use a workspace-relative path under `.tmp/tests/` for manual/test runs; create the parent directory first:

```powershell
New-Item -ItemType Directory -Force .tmp/tests | Out-Null
python -m despesas --data-file .tmp/tests/manual.json list
```

The option is also used by automated CLI tests to give each scenario an isolated file. Repository/service tests pass their own file path under `.tmp/tests/`.

Each data file uses a persistent lock file named `.<filename>.lock` in the same directory. The CLI reserves hidden names ending in `.lock` for this purpose. Leave the lock file in place while CLI processes may be running. The lock serializes CLI writes from the initial read through atomic replacement.

Path containment is checked when the CLI resolves `--data-file`. Concurrent filesystem changes can redirect later operations if another process replaces a directory, data path, or lock file involved in the transaction. Run the CLI in a workspace whose path components are controlled by the local user.

## Basic CLI contract

All amounts are decimal BRL strings with at most two fractional digits. Dates use `YYYY-MM-DD`. The following command shape is the baseline interface to implement and test:

```text
python -m despesas [--data-file PATH] add --amount VALUE --description TEXT --category NAME --date YYYY-MM-DD
python -m despesas [--data-file PATH] list [--category NAME] [--from-date YYYY-MM-DD --to-date YYYY-MM-DD]
python -m despesas [--data-file PATH] summary [--category NAME] [--from-date YYYY-MM-DD --to-date YYYY-MM-DD]
python -m despesas [--data-file PATH] edit ID [--amount VALUE] [--description TEXT] [--category NAME] [--date YYYY-MM-DD]
python -m despesas [--data-file PATH] delete ID
```

`edit` requires at least one field option and changes only supplied fields. Period filtering supplies both `--from-date` and `--to-date`, inclusively. Category matching trims edge whitespace and ignores case. List output shows the stable ID and every expense field; summary output shows BRL total and category subtotals. Invalid input and storage failures produce a clear error and a non-success exit status. An empty list/filter is reported clearly; an empty summary has total zero.

The global `--data-file` option must appear before the command. For example, after creating `.tmp/tests/`, this adds an expense and queries it from the same workspace-local file:

```powershell
python -m despesas --data-file .tmp/tests/manual.json add --amount 12.30 --description "Coffee" --category "Food" --date 2024-01-02
python -m despesas --data-file .tmp/tests/manual.json list
```

Successful listing includes the generated ID and each field; monetary output uses Brazilian formatting, such as `R$ 12,30`. Empty lists and filters print `Nenhuma despesa encontrada.`; empty summaries additionally print `Total: R$ 0,00`.

## Validation scenarios

1. **Register and persist**: run `add` with a valid amount, description, category, and date using `--data-file .tmp/tests/manual.json`; run `list`; restart with the same path and confirm the ID and fields remain unchanged.
2. **Reject invalid input safely**: try an empty description, invalid calendar date, zero/negative/non-finite amount, and amount with more than two decimals. Confirm each error identifies the invalid field and saved data is unchanged.
3. **Filter and summarize**: create expenses across categories and dates; use `list --category ...` and `--from-date ... --to-date ...`; compare matching rows, total, and category subtotals with known values. Confirm equivalent category labels group together.
4. **Edit and delete**: use `edit ID` with one field option and confirm other fields and ID are preserved; attempt an invalid edit and confirm no field changes; use `delete ID` and confirm other records remain.
5. **Exact totals**: use amounts and a sufficiently large fixture to verify total and subtotals are exact. Aggregation uses integer centavos derived from validated Decimal tuples, so it does not depend on Decimal context precision or round silently.
6. **Persistence failure**: simulate a repository write failure in a test fixture under `.tmp/tests/`; confirm an actionable error is shown and the prior valid data file remains readable and unchanged.

See [data-model.md](data-model.md) for canonical field and validation rules. These are validation scenarios, not implementation code or a test suite.
