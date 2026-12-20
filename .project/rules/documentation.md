# Code Documentation Instructions & Guidelines

## 1. Directory Structure & Path Mirroring
- **Documentation Root:** All documentation must be placed under the `.docs/` directory located at the project root.
- **Path Mirroring:** The documentation file structure must mirror the source code directory, dropping root or source prefixes (e.g., source file `<root>/src/eNuts/__shell.py` maps to documentation path `<root>/.docs/eNuts/shell.md`).
- **Core Files:** Every documentation directory and project environment will include:
  - `<filename>.md` (mirroring the respective code file name).
  - `requirement.md` (project requirements and design decisions).
  - `implementation.md` (low-level implementation details and workflows).

see the file format from <root>/.kilocode/templates/documentTemplates.md

## 2. Required reading order

Before source-code search:

1. `.docs/rules/inventory.md`
2. `.docs/rules/build_knowledge.md`
3. `.docs/rules/namingConventions.md`
4. `.docs/rules/codingStyle.md`
5. `.docs/rules/documentation.md`
6. The task BRIEF and its referenced prerequisites.

## 3. Implementation BRIEFs

Every implementation BRIEF must have separate `Prerequisites` and `Build Instructions` sections.

The `Prerequisites` section must direct the implementer to read and satisfy `.docs/rules/BRIEF_PREREQUISITES.md`.

Keep task-specific design, phases, acceptance criteria, and verification in `Build Instructions`.

Every phase must be independently verifiable and define scope, completion criteria, and an executable automated test plan.

## 4. Build knowledge

Maintain `.docs/rules/BUILD_KNOWLEDGE.md` as accumulated verified technical knowledge.

Record actual library/module responsibilities, interactions, architecture, lifecycle, dependencies, project patterns, decision rationale, limitations, defects, test approaches, and lessons.

Update it during implementation. Label assumptions and unverified observations.

## 5. Inventory

Maintain `.docs/rules/inventory.md` as the first-stop source navigation guide.

Update it when source structure, module responsibilities, entry points, or architectural relationships change.

## 6. Failures and blocks

Maintain `.docs/rules/FAILURES_AND_BLOCKS.md`.

It is not an agent task queue. The implementer records findings and evidence; the `Action` field records the user's decision:

- `Pending Discussion`
- `Resolve`
- `Ignore`
- `Move to TODOs`

Do not change an action without user direction. When moving an item to TODOs, use the repository's existing TODO convention.

## 7. Accuracy

- Document verified behavior as fact.
- Distinguish existing behavior, intended behavior, assumptions, and proposed changes.
- Keep paths current.
- Do not claim tests passed unless they were actually run and passed.