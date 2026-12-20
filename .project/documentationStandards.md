# Documentation Standards

## Purpose

eNuts maintains separate documentation locations according to responsibility.

The goal is to make project information discoverable, avoid duplication,
and preserve a clear distinction between implementation documentation,
project governance, and task history.

## Documentation Locations

### `.docs/` — Source-Code Documentation

Contains technical documentation for source modules, components, interfaces,
workflows, requirements, and implementation details.

Its directory structure should follow the source-code hierarchy.

### `.project/` — Project Documentation

Contains project-wide documentation and records, including:

- Coding and documentation standards.
- Inventory and accumulated technical knowledge.
- Prerequisites and technical specifications.
- Instruction history and acceptance criteria.
- Failures, blockers, ignored issues, and TODOs.
- Rules and reusable templates.

### `.project/templates/` — Document Templates

Contains reusable document formats.

Templates should support consistent documentation without forcing every
document into an identical structure.

### `.project/rules/` — Document-Specific Rules

Contains rules governing their respective documents and workflows.

See `.project/rules/readme.md` for the rule index.

### `.project/instructions/` — Instruction History

Preserves original user instructions and the agent's articulated
interpretations.

### `.project/acceptanceCriteria/` — Acceptance Criteria

Contains task-specific acceptance criteria, separately from instructions.

### `.test/` — Automated Verification

Contains executable tests, fixtures, and test utilities.

## Single Source of Truth

Each information category must have one authoritative location.

Other documents should reference that location instead of maintaining
competing copies.

Examples:

- Source locations: `.project/inventory.md`
- Source component behavior: `.docs/`
- Project-wide technical knowledge: `.project/buildKnowledge.md`
- Coding conventions: `.project/codingStandards.md`
- Task instructions: `.project/instructions/`
- Task completion conditions: `.project/acceptanceCriteria/`
- Test execution evidence: `.project/` test-result records
- Investigation findings: `.project/failuresAndBlocks.md`

## Maintenance

Documentation is part of implementation.

When implementation changes, update the corresponding documentation,
cross-references, and verification records.

See `.project/rules/documentationStandards.md` for the detailed maintenance
requirements.