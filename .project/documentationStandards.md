# Documentation Standards

This document governs `.project/documentationStandards.md` and the
organization and maintenance of `.docs/`.

## 1. Documentation Responsibilities

Documentation is divided by responsibility.

### `.docs/` — Source-Code Documentation

Use `.docs/` for documentation directly related to source code and technical
implementation.

Examples:

- Component and module responsibilities.
- Interfaces and contracts.
- Component requirements.
- Implementation details.
- Workflows and data flow.
- Component-specific design decisions.
- Technical integration details.

Preserve the existing hierarchy that mirrors the source structure.

### `.project/` — Project-Wide Documentation

Use `.project/` for project-wide standards, governance, architecture knowledge,
instructions, specifications, investigation records, and work tracking.

Do not move project governance or task history into `.docs/`.

### Root `README.md`

The repository-root README introduces the project and explains its
documentation structure.

It must provide links to the relevant project documentation.

## 2. Source Documentation Organization

Documentation paths should correspond to their source locations, omitting
the `src/` prefix where appropriate.

For example:

`src/eNuts/application/__shell.py`

maps to:

`.docs/eNuts/application/shell.md`

Use the existing documentation hierarchy and naming conventions.

Do not create duplicate documents for the same component.

## 3. Documentation Content

Use the applicable templates under `.project/templates/` as guidance.
See `.project/rules/templates.md` for the maintained template collection.

Templates are starting points, not mandatory structures. Adapt them to the
component and the information being documented.

Documentation should explain actual behavior, responsibilities, interfaces,
constraints, and important implementation decisions.

## 4. Accuracy

- Verify implementation details against source code or executed tests.
- Distinguish current behavior from intended behavior.
- Identify assumptions and unverified observations.
- Do not document proposed behavior as implemented behavior.
- Do not claim tests passed unless they were executed.
- Keep source paths and cross-references current.

## 5. Maintenance

Update relevant documentation when:

- A component is introduced or removed.
- A component's responsibilities change.
- An interface or contract changes.
- A workflow or lifecycle changes.
- An architectural decision changes.
- A documented limitation is resolved or discovered.
- A test or verification approach changes materially.

Documentation maintenance is part of implementation completion.

## 6. References

Use repository-root-relative paths.

Prefer links to authoritative documents rather than copying their contents.

The inventory is the source of truth for source locations.
BuildKnowledge is the source of truth for accumulated project-wide technical
knowledge.
Coding standards are the source of truth for naming and coding conventions.

## 7. Exclusions

Do not use `.docs/` for:

- Project governance and general coding standards.
- Build-specific instruction history.
- Acceptance criteria records.
- Inventory generation rules.
- General failure and TODO tracking.
- Accumulated project-wide architecture knowledge.

Runtime and diagnostic log directories are not documentation locations.