# eNuts Project Rules Index

This directory contains rules governing project documents, collections, and
recurring project workflows.

Project-wide governance and technical knowledge are maintained in `.project/`.
Source-code documentation is maintained in `.docs/`.
Automated tests and related resources are maintained in `.test/`.

## Document and Collection Rules

| Rule | Governs |
|---|---|
| `acceptanceCriteria.md` | `.project/acceptanceCriteria/` |
| `buildKnowledge.md` | `.project/buildKnowledge.md` |
| `codingStandards.md` | `.project/codingStandards.md` |
| `documentationStandards.md` | `.project/documentationStandards.md` and `.docs/` |
| `failuresAndBlocks.md` | `.project/failuresAndBlocks.md` |
| `ignoredIssues.md` | `.project/ignoredIssues.md` |
| `inventory.md` | `.project/inventory.md` |
| `knownIssues.md` | `.project/knownIssues.md` |
| `prerequisites.md` | `.project/prerequisites.md` |
| `summary.md` | `.project/summary.md` |
| `templates.md` | `.project/templates/` |
| `themeSpecification.md` | `.project/themeSpecification.md` |
| `todos.md` | `.project/todos.md` |

## Workflow Rules

| Rule | Governs |
|---|---|
| `buildBrief.md` | Interpretation and preparation of task briefs |
| `instructions.md` | Instruction records in `.project/instructions/` |
| `testing.md` | Test creation, execution, and result reporting |

## Self-Governing Documents

`.project/readme.md` is the project's overall governance document.

It is self-governing and does not require a separate rule file. Its
responsibility is to describe the overall governance structure and the
relationships between project documents.

This index identifies the rules that govern individual documents,
collections, and workflows. It does not replace or duplicate their contents.

## Directory Creation

Rules may define the responsibilities of directories that do not yet exist.

Do not create `.project/instructions/` or `.project/acceptanceCriteria/`
merely because their rules or references exist.

Create these directories when actual instruction records or acceptance
criteria need to be stored.

## Index Maintenance

- Keep this index aligned with the actual rule files.
- Add an entry when a governing rule is introduced.
- Remove entries when a rule is retired.
- Each rule must govern a clearly identified document, collection, or workflow.
- Do not create artificial rule/document pairs.
- Do not duplicate the contents of individual rules in this index.
- Use repository-root-relative paths.