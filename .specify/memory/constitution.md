<!--
Sync Impact Report
- Version change: none → 1.0.0 (initial constitution)
- Modified principles: none; all five principles established
- Added sections: Project Constraints; Delivery and Review
- Removed sections: none
- Follow-up TODOs: none
-->
# Spec Kit Pilot Constitution

## Core Principles

### I. Python Standard Library Only
Implementation MUST use Python and its standard library. The project MUST NOT install or add
external dependencies. This keeps the pilot self-contained and reproducible.

### II. Proportionate Simplicity
Solutions MUST use the simplest design that meets the verified requirements. Complexity MUST be
proportionate to the project's scope.

### III. Verifiable Requirements
Requirements and acceptance criteria MUST be objective, specific, and verifiable. Work MUST be
traceable from requirements through tasks and implementation to relevant tests.

### IV. Relevant Automated Tests
Relevant behavior MUST have automated tests. Tests MUST verify acceptance criteria and protect
data integrity.

### V. Explicit Failure and Data Integrity
Errors MUST be handled explicitly; failures MUST NOT be silent. Operations MUST preserve data
integrity, including when an error occurs.

## Project Constraints

Project work MUST NOT communicate externally, install dependencies, add extensions, hooks, or
event handlers, access files outside the workspace, alter existing security policies, or create
commits automatically.

## Delivery and Review

An implementation MUST receive independent review before approval. Review MUST verify its
requirements traceability, relevant automated tests, explicit error handling, and preservation of
data integrity.

## Governance

This constitution governs project requirements and implementation. Amendments MUST update this
document and its version. Version changes MUST follow semantic versioning: MAJOR for incompatible
governance changes, MINOR for new or materially expanded principles or sections, and PATCH for
clarifications and non-semantic edits. Each proposed implementation MUST be reviewed for compliance
with this constitution before approval. No additional governance mechanism is established here.

**Version**: 1.0.0 | **Ratified**: 2026-12-02 | **Last Amended**: 2026-12-02
