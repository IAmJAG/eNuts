# Project Document Templates

These templates provide starting formats for project and source-code
documentation.

Adapt each template to the actual task or component. Do not add empty sections
that provide no useful information.

## 1. Source-Code Documentation Template (`filename.md`)

```markdown
# Component Name

## Overview

Describe the component's purpose, responsibilities, and scope.

## Design Context

Explain relevant architectural decisions, dependencies, and constraints.

## Classes

### `ClassName`

- **Purpose:** Responsibilities of the class.
- **Attributes:** Important public and private state.
- **Methods:** Important methods and behavior.
- **Dependencies:** Relevant collaborators and interfaces.

## Functions

### `functionName`

- **Purpose:** Function responsibility.
- **Arguments:** Names, types, and meaning.
- **Returns:** Return type and meaning.
- **Exceptions:** Relevant exceptions.
- **Behavior:** Important logic and side effects.

## Constants and Globals

Describe relevant module-level constants and global state.

## Interfaces and Contracts

Describe public interfaces, events, signals, messages, or protocols.

## Workflows

Explain important execution paths and interactions.

## Constraints and Failure Behavior

Document edge cases, limitations, and failure handling.

## Sample Usage

Provide a verified usage example where useful.

## Related Documents

Link requirements, implementation details, tests, and related components.
```

## 2. Requirements Document Template (`requirement.md`)

```markdown
# Requirements and Design Specifications

## 1. Overview

Describe the component or feature and its intended outcome.

## 2. Functional Requirements

- **FR-001:** Description of the functional requirement.
- **FR-002:** Description of the functional requirement.

## 3. Non-Functional Requirements

- **NFR-001:** Performance, reliability, security, or maintainability target.

## 4. Constraints

Describe platform, dependency, compatibility, and architectural constraints.

## 5. Design Decisions

Describe significant decisions and their rationale.

## 6. Related Components

List affected modules and their responsibilities.

## 7. References

Link relevant source documentation and project-wide specifications.
```

## 3. Implementation Details Template (`implementation.md`)

```markdown
# Implementation Details

## 1. Architecture Overview

Describe the implementation structure and component boundaries.

## 2. Module Mapping

| Source Path | Responsibility | Related Documentation |
|---|---|---|
| `src/example/module.py` | Example responsibility | `.docs/example/module.md` |

## 3. Core Workflows

Describe execution sequences and data flow.

## 4. Interfaces and Dependencies

Describe contracts and collaborating components.

## 5. Lifecycle and Resource Ownership

Describe initialization, execution, cleanup, and ownership.

## 6. Error Handling

Describe failure behavior and recovery.

## 7. Verification

Reference relevant automated tests and known limitations.
```

## 4. Acceptance Criteria Template

```markdown
# Acceptance Criteria — <Task ID>

- **Task:** <Task title>
- **Instruction:** <Path to instruction record>
- **Status:** Proposed

## Criteria

### AC-001 — <Criterion title>

- **Requirement:** Observable condition that must be satisfied.
- **Origin:** Explicit / Agent-proposed / User-approved.
- **Rationale:** Why this criterion is required.
- **Verification:** Automated / Manual / Other.
- **Tests:** References to test cases.
- **Status:** Proposed.

## Verification Gaps

Record criteria that cannot currently be verified and explain why.

## Completion Summary

Summarize passed, failed, blocked, and unverified criteria.
```

## 5. Automated Test Documentation Template

```markdown
# Test Specification — <Component or Feature>

## Purpose

Describe the behavior being verified.

## Acceptance Criteria

- `AC-001`
- `AC-002`

## Test Scope

Describe the unit, integration, UI, or end-to-end scope.

## Preconditions and Fixtures

Describe required setup, fixtures, dependencies, and test data.

## Test Cases

### TC-001 — <Test name>

- **Given:** Initial conditions.
- **When:** Action or event.
- **Then:** Expected observable result.
- **Criteria:** AC-001.

## Failure and Boundary Cases

Describe relevant invalid inputs, failures, and edge cases.

## Execution

Record the command used to run the tests.

## Related Tests

Link relevant test modules and fixtures.
```

## 6. Test Result Template

```markdown
# Test Result — <Task ID>

- **Date:** YYYY-MM-DD
- **Commit:** <Commit SHA>
- **Environment:** <Relevant environment>
- **Scope:** <Test scope>

## Execution

| Command | Result | Notes |
|---|---|---|
| `<command>` | Passed / Failed / Blocked | <Details> |

## Summary

- Passed:
- Failed:
- Skipped:
- Blocked:
- Not Run:

## Failures

Describe each failure and link relevant logs or evidence.

## Acceptance Criteria Verification

| Criterion | Test Reference | Result | Evidence |
|---|---|---|---|
| AC-001 | TC-001 | Passed / Failed | <Evidence> |

## Limitations

Record environmental limitations and verification gaps.

## Conclusion

State whether the tested scope passed and what remains unverified.
```

## 7. Failure Report Template

```markdown
# Failure — <Short Title>

- **ID:** FAIL-<ID>
- **Date:** YYYY-MM-DD
- **Status:** Open

## Finding

Describe the observed failure.

## Expected Behavior

Describe the expected outcome.

## Actual Behavior

Describe what happened.

## Affected Area

Identify relevant modules, workflows, or components.

## Evidence

Provide reproduction steps, logs, test output, or source references.

## Suspected Cause

Separate hypotheses from verified facts.

## Impact

Describe the consequences and affected functionality.

## Action

Pending Discussion / Resolve / Ignore / Move to TODOs
```

## 8. Blocker Report Template

```markdown
# Blocker — <Short Title>

- **ID:** BLOCK-<ID>
- **Date:** YYYY-MM-DD
- **Status:** Active

## Blocked Work

Identify the task, phase, or acceptance criterion that cannot proceed.

## Blocking Condition

Describe the exact condition preventing progress.

## Evidence

Provide logs, failed commands, missing dependencies, or other evidence.

## Attempts

Describe what has already been tried.

## Required Resolution

Describe what must happen before work can continue.

## Workaround

Describe any safe alternative, if available.

## Impact

Describe schedule, scope, quality, or verification consequences.

## Action

Pending Discussion / Resolve / Ignore / Move to TODOs
```

## 9. TODO Template

```markdown
# TODO — <Short Title>

- **ID:** TODO-<ID>
- **Date Added:** YYYY-MM-DD
- **Status:** Open
- **Origin:** <Instruction, failure, enhancement, or other source>

## Objective

Describe the work to be completed.

## Reason

Explain why the work is deferred or required.

## Scope

Describe expected changes and affected components.

## Dependencies

List prerequisites and related tasks.

## Completion Conditions

Describe what must be true when the TODO is completed.

## Verification

Identify expected automated or manual verification.

## References

Link related instruction, acceptance criteria, and investigation records.
```

## 10. Ignored Issue Template

```markdown
# Ignored Issue — <Short Title>

- **ID:** IGNORE-<ID>
- **Date:** YYYY-MM-DD
- **Decision:** User-approved Ignore

## Original Finding

Preserve the original failure or investigation finding.

## Evidence

Link the original evidence and affected components.

## User Decision

Record the user's decision and any explanation provided.

## Scope of Ignore

Clarify exactly what is being ignored.

## Known Consequences

Record accepted risks, limitations, or remaining effects.

## Reconsideration Conditions

Describe conditions that would justify reopening the issue.

## References

Link the original failure/block report and related tasks.
```

## 11. Instruction Record Template

```markdown
# Instruction Record — <Task ID>

- **Title:** <Task title>
- **Type:** Build / Correction / Enhancement / Refactoring / Other
- **Date Received:** YYYY-MM-DD
- **Acceptance Criteria:** <Path>

## Original Instruction

See `originalInstruction.md`. Preserve the user's original wording.

## Agent Interpretation

See `agentInterpretation.md`.

## Related Instructions

Link corrections, clarifications, and superseding instructions.
```