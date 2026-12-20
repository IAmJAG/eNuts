# Brief and Task Instruction Guide

## Purpose

This document explains how agents should interpret, document, and organize
instructions received for work on eNuts.

A brief is a record of requested work. It is not necessarily a formally
structured specification.

Instructions may be provided as:

- Paragraphs or conversational messages.
- Numbered or unordered lists.
- Technical specifications.
- User stories or scenarios.
- Code comments or annotations.
- Bug descriptions and reproduction steps.
- Corrections to previous instructions.
- Enhancements to existing functionality.
- References to files, screenshots, or other supporting material.
- A combination of these formats.

Do not reject or unnecessarily restructure an instruction because it does
not follow a preferred format.

## 1. Instruction Record

Every actionable instruction must be preserved in `.project/instructions/`.

The record must retain two distinct representations:

1. **Original Instruction** — the user's instruction, preserved as received.
2. **Agent Interpretation** — the agent's articulated understanding of the
   requested work.

These records must remain distinguishable. The agent must not silently
rewrite the original instruction to match its interpretation.

See `.project/rules/instructions.md`.

## 2. Acceptance Criteria

Acceptance criteria are maintained separately from the instruction record.

They define the observable conditions that determine whether the work is
complete.

If the original instruction does not provide sufficient acceptance criteria,
the agent should propose them based on the instruction and its interpretation.

The agent must distinguish explicit criteria from inferred criteria.
Material assumptions or scope changes require user clarification or approval.

See `.project/rules/acceptanceCriteria.md`.

## 3. Types of Work

A task may belong to one or more of the following categories.

### 3.1 Build

Introduces a new component, subsystem, capability, or substantial workflow.

The record should clarify the intended outcome, affected areas, integration
requirements, dependencies, lifecycle responsibilities, and verification.

### 3.2 Correction

Changes existing behavior to correct a defect or deviation from intended
behavior.

The record should preserve the observed problem, expected behavior,
reproduction details, relevant evidence, and regression expectations.

### 3.3 Enhancement

Extends or improves an existing capability without necessarily correcting
a defect.

The record should distinguish existing behavior from the requested behavior
and identify compatibility or regression considerations.

### 3.4 Refactoring

Changes internal structure or implementation while intending to preserve
observable behavior.

The record should identify the behavior that must remain unchanged and
the reasons for the structural change.

### 3.5 Maintenance

Covers dependency updates, compatibility work, cleanup, configuration,
performance, reliability, or other maintenance activities.

The record should identify affected dependencies, constraints, risks, and
verification requirements.

### 3.6 Investigation or Research

Requests analysis without necessarily authorizing implementation.

The record should define the questions to investigate, evidence to collect,
expected findings, and any decision required from the user.

Do not treat an investigation request as authorization to modify code.

### 3.7 Documentation or Test Work

Changes project documentation, source documentation, test coverage,
test infrastructure, or verification processes.

The record should identify the authoritative documents or behaviors affected.

### 3.8 Other

Use this category when the instruction does not fit the above descriptions.
Describe the work directly rather than forcing it into an unsuitable category.

## 4. Recommended Information

A brief may contain any useful combination of:

- Objective and expected outcome.
- Background and context.
- Existing behavior.
- Requested behavior.
- Scope and affected components.
- Constraints and exclusions.
- Dependencies and integration points.
- Design preferences or decisions.
- Risks and edge cases.
- Acceptance criteria.
- Verification expectations.
- References and supporting material.

These are guidance points, not mandatory headings for every instruction.

## 5. Build Instructions and Prerequisites

When implementation is requested, keep mandatory prerequisites separate
from task-specific build instructions.

The task record must identify the applicable prerequisites and the actual
implementation scope.

See `.project/prerequisites.md`.

## 6. Implementation and Verification

The agent must:

- Verify the existing implementation before proposing changes.
- Use the inventory to locate relevant source code.
- Inspect callers, dependencies, and integration points.
- Establish a test baseline.
- Create or update tests for applicable acceptance criteria.
- Record actual verification results.
- Update relevant project and source documentation.
- Record unresolved failures and blockers.
- Append meaningful actions, decisions, and verification outcomes to the
  task activity log.
- Produce a final report with acceptance status and evidence links when
  the task directory exists.

See `.project/rules/testing.md` and `.project/rules/instructions.md`.

## 7. Changes to Existing Instructions

Corrections, clarifications, and additional instructions must be preserved
without destroying the original record.

When a later instruction changes an earlier one:

- Preserve the earlier original instruction.
- Record the new instruction separately or as a clearly identified addition.
- Update the agent interpretation with a traceable explanation.
- Identify superseded requirements without deleting their history.
- Update acceptance criteria when the approved scope changes.
- Append an activity-log event for the clarification or decision.

## 8. Traceability of User Responses and Agent Actions

When the user clarifies, approves, rejects, or defers work, the agent must
preserve:

- The user's input (exact wording when material).
- The agent's articulated interpretation of that input.
- The resulting decision status.
- The actions taken because of that decision.

These records belong in the task activity log. They complement, and do not
replace, the original instruction and interpretation files.

## 9. Flexibility

This guide is intended to help agents understand and preserve instructions.

It must not be used as a rigid template that forces every user instruction
into the same structure.

The original instruction takes precedence as the audit reference. The agent
interpretation exists to make the intended work explicit and verifiable.