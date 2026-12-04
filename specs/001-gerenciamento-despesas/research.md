# Research: Gerenciamento de Despesas Pessoais

## Decision: Python standard library only

**Rationale**: Constitution Principle I requires Python and prohibits external dependencies. The existing requirement set needs only argument parsing, JSON, decimal arithmetic, date parsing, filesystem operations, and automated tests, all available in the standard library.

**Alternatives considered**: Third-party CLI frameworks and validation packages were excluded by the constitution and are unnecessary for this pilot.

## Decision: JSON file with atomic replacement

**Rationale**: The feature is local, single-user, and modest in scope. A JSON document is inspectable and needs no server. Serialize the complete new state to a temporary file in the same directory and replace the prior file only after the write succeeds to reduce partial-write risk. Malformed existing data must be reported without silently replacing it.

**Alternatives considered**: SQLite provides transactional storage but adds more structure than needed for the described single-user pilot. Directly overwriting JSON risks truncating valid data on failure.

## Decision: Decimal arithmetic and normalized category keys

**Rationale**: Parse and validate currency with `decimal.Decimal` to avoid binary floating-point errors. Convert accepted values exactly to arbitrary-precision integer centavos for aggregate calculations, avoiding Decimal context-precision rounding even for large datasets. Keep the entered category label for display while comparing `strip().casefold()` keys, matching the clarified filtering/grouping behavior.

**Alternatives considered**: Binary floating point and case-sensitive category matching conflict with explicit requirements.

## Decision: Standard-library `unittest`

**Rationale**: Automated tests are required by Constitution Principle IV; `unittest` avoids external test dependencies. Use temporary directories for persistence tests to avoid changing user data.

**Alternatives considered**: External test frameworks are prohibited by the constitution.

## Decision: Keep application and test data in the workspace

**Rationale**: The default file is workspace-root `.data/despesas.json`; `--data-file PATH` selects a separate fixture under `.tmp/tests/`. Automated temporary directories also live below `.tmp/tests/`, keeping application and test data within the workspace.

**Alternatives considered**: User application-data and system temporary directories fall outside the workspace boundary.
