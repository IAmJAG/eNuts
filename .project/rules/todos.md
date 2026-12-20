# TODO Rules

This document governs `.project/todos.md`.

## Purpose

Record approved or explicitly deferred work for future implementation.

TODOs represent future work, not unresolved investigation findings.

## Entry Requirements

Each TODO must identify:

- Unique TODO ID.
- Objective and reason.
- Originating instruction or finding.
- Affected components.
- Scope and dependencies.
- Completion conditions.
- Expected verification.
- Current status.

Use the TODO template in `.project/templates/documentTemplates.md`.

## Creation Authority

Create a TODO when:

- The user explicitly requests future work to be recorded.
- The user selects Move to TODOs for a finding.
- An instruction explicitly defers an identified scope of work.

Do not independently convert an investigation finding into an approved
TODO.

## Maintenance

- Preserve completed TODOs as historical records unless the user directs
  otherwise.
- Link completed work to its implementation and test evidence.
- Do not silently expand a TODO's scope.
- Keep related instruction and acceptance criteria references current.