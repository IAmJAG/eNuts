# eNuts Build Knowledge

This is the accumulated, reusable technical knowledge reference.

Read it before each implementation task and update it as verified knowledge is learned.

It is not a task brief or a replacement for `.docs/rules/inventory.md`.

## Maintenance Rules
- Record verified facts about the current codebase.
- Describe what each library or module actually does in eNuts.
- Record interactions and data/control flow.
- Capture initialization, lifecycle, shutdown, threading, process boundaries, and runtime assumptions.
- Record project-specific patterns and the rationale for important architecture decisions.
- Document limitations, defects, edge cases, test approaches, and lessons.
- Update this document throughout implementation, not only at the end.
- Label assumptions and unverified observations.
- Revise obsolete knowledge when behavior changes.

## 1. Architecture and Runtime

Document verified architectural boundaries, process layout, startup/shutdown sequence, threading model, and important data flows.

## 2. Libraries and Frameworks

For each relevant library or framework, record:

- where it is used;
- its actual responsibility in eNuts;
- important configuration and lifecycle requirements;
- integration points and constraints;
- relevant tests and known failure modes.

## 3. Module Responsibilities and Interactions

Describe significant modules, service ownership, interfaces, message contracts, and dependencies.

Avoid duplicating the complete file inventory. Refer to `.docs/rules/inventory.md`.

## 4. Project Patterns and Conventions

Record established patterns for:

- UI construction;
- services;
- messaging;
- persistence;
- error handling;
- logging;
- configuration;
- testing.

## 5. Architecture Decisions and Rationale

For each significant decision, capture:

- the problem;
- the chosen approach;
- alternatives considered, where known;
- the reason for the choice.

## 6. Testing and Debugging Knowledge

Record useful test fixtures, commands, synthetic data approaches, integration test boundaries, diagnostics, and lessons from failures.

## 7. Known Limitations and Lessons

Track verified limitations, unresolved technical debt, fragile integration points, and lessons that should influence future implementation work.

## 8. Build-Specific Findings

Add dated or task-labelled findings when useful. Promote broadly reusable knowledge into the relevant sections above.

## Initial State

Do not invent technical findings to make this document look complete.

Populate it from source inspection and executed tests during the first applicable build.