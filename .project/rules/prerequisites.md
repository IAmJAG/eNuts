# Implementation Prerequisites Rules

This document governs `.project/prerequisites.md`.

## Purpose

The prerequisites document defines mandatory preparation requirements
for implementation work and explains how those requirements apply to
investigation-only and documentation-only tasks.

It establishes the minimum conditions for beginning implementation.

## Mandatory Use

- Every implementation instruction must reference `.project/prerequisites.md`.
- Implementation must not begin until all applicable mandatory prerequisites
  are completed.
- Task-specific prerequisites may extend the requirements.
- Task-specific instructions must not remove, weaken, or bypass mandatory
  prerequisites.
- If work changes from investigation or documentation into implementation,
  the implementation readiness gate must be satisfied before implementation.

## Applicability

Prerequisites must be applied according to the actual scope of the task.

### Implementation

Implementation tasks must satisfy the applicable baseline, documentation,
source-understanding, testing, acceptance, verification, and readiness
requirements.

### Investigation

Investigation-only tasks must establish a sufficient baseline, inspect
relevant documentation and source material, define investigation questions,
and gather supporting evidence.

They are not required to satisfy implementation readiness conditions
when no implementation is authorized.

Investigation must not be treated as authorization to modify application
behavior.

### Documentation

Documentation-only tasks must establish the baseline, identify authoritative
documents, follow applicable documentation standards, verify source accuracy,
and check affected references.

They are not required to establish an unrelated application test baseline.

## Non-Applicable Requirements

When a prerequisite does not apply:

- The agent must identify it.
- The agent must explain why it does not apply.
- The agent must identify alternative verification when appropriate.
- The agent must not silently omit the requirement.

A task-specific brief may clarify applicability but must not use an
applicability explanation to bypass a requirement that is necessary
for the actual task.

## Blocked Requirements

When a prerequisite cannot be completed:

- Record the blocker and supporting evidence.
- Explain its effect on the requested work.
- Determine whether safe work can continue without bypassing the requirement.
- Do not report the prerequisite as completed.

## Maintenance

- Do not remove or weaken mandatory prerequisites without user approval.
- Keep references aligned with the current project structure.
- Keep prerequisites separate from task-specific build instructions.
- Do not duplicate acceptance criteria governance or testing rules here.
- Update this document when project-wide implementation requirements change.
- Keep the distinction between implementation, investigation, and
  documentation tasks explicit.

## Relationship to Other Rules

- `.project/rules/buildBrief.md` governs the interpretation and organization
  of task instructions.
- `.project/rules/acceptanceCriteria.md` governs acceptance criteria.
- `.project/rules/testing.md` governs test planning, execution, and reporting.
- `.project/rules/documentationStandards.md` governs documentation structure
  and maintenance.

This document establishes prerequisites; it does not replace those rules.

## Authority

The user retains authority over changes to mandatory project prerequisites.

Every implementation instruction must reference `.project/prerequisites.md`.

A task-specific brief may add requirements but must not silently bypass
mandatory prerequisites.