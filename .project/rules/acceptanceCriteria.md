# Acceptance Criteria Governance

This document governs `.project/acceptanceCriteria/`.

## 1. Purpose

Acceptance criteria define the observable conditions that must be satisfied
for a task to be considered complete.

They are maintained separately from the original instruction and agent
interpretation.

The instruction describes what was requested. Acceptance criteria describe
how completion will be evaluated.

## 2. Task Association

Every acceptance criteria document must reference its corresponding task ID
and instruction record.

Recommended filename:

`<task-id>-<task-name>.md`

Do not combine unrelated tasks into one acceptance criteria document.

## 3. Deriving Criteria

When the user provides acceptance criteria, preserve their intent and
reference the original instruction.

When the user does not provide them, the agent must propose criteria derived
from:

- The original instruction.
- The agent interpretation.
- Verified existing behavior.
- Relevant project standards.
- Necessary regression and integration expectations.

Each criterion must be identified as one of:

- **Explicit** — directly stated or unambiguously required by the user.
- **Agent-proposed** — derived by the agent because the instruction did not
  define the condition sufficiently.
- **User-approved** — explicitly accepted by the user.

Do not represent an agent-proposed criterion as user-approved.

If a proposed criterion changes scope, introduces a meaningful design
decision, or creates a material behavioral requirement, obtain clarification
or approval before implementation.

## 4. Criterion Quality

Each criterion must be:

- Specific.
- Observable.
- Verifiable.
- Relevant to the requested outcome.
- Clear about expected behavior.
- Independent where practical.
- Traceable to an instruction or approved decision.

Avoid subjective statements such as "works correctly" unless accompanied
by measurable or observable conditions.

## 5. Criterion Identification

Assign stable identifiers:

- `AC-001`
- `AC-002`
- `AC-003`

Do not renumber existing criteria when adding or removing other criteria.

When a criterion is superseded, retain its identifier and mark it as
superseded with a reference to the replacement.

## 6. Test Mapping

Every criterion must identify its verification method.

Prefer automated tests.

Where applicable, map criteria to:

- Automated unit tests.
- Automated integration tests.
- Automated UI tests.
- Regression tests.
- Manual verification.

A criterion requiring automated verification should not be considered
verified merely because a test was written.

The test must actually be executed and its result recorded.

If automation is not practical, document:

- Why automation is not practical.
- The alternative verification method.
- The evidence required.
- What remains unverified.

See `.project/rules/testing.md`.

## 7. Status Model

Distinguish three levels of status. Do not collapse them into one field.

### 7.1 Document-level status (acceptance criteria file header)

| Field | Meaning |
|---|---|
| **Criteria status** | Lifecycle of the criteria set itself: Proposed, User-approved, Superseded |
| **Verification status** | Aggregate of criterion results: Not started, In progress, Verified, Partially verified, Failed |
| **User acceptance** | Whether the user has formally accepted the task outcome: Pending, Accepted, Rejected |

A task may have **implementation complete** and **criteria verified** while
**user acceptance** remains Pending. Do not equate agent verification with
user acceptance.

### 7.2 Criterion-level status

Use these statuses on individual criteria:

- **Proposed** — drafted by the agent, not yet approved where approval is
  required.
- **Approved** — accepted as a criterion for the task (by the user when
  material, or as an objective derivation from explicit requirements).
- **In Progress** — implementation or verification is underway.
- **Passed** — the criterion has been verified successfully with evidence.
- **Failed** — verification demonstrates that the criterion is not satisfied.
- **Blocked** — verification cannot proceed because of a documented blocker.
- **Not Applicable** — justified and explicitly explained.
- **Superseded** — replaced by a later approved criterion.

Do not mark a criterion as Passed without evidence.

### 7.3 Instruction-record and final-report status

- **Implementation status** (task README / final report): Open, In progress,
  Complete, Partial, Blocked, Cancelled.
- **User acceptance** remains separate and defaults to Pending until the user
  explicitly accepts or rejects the outcome.

## 8. Completion

A task must not be reported as fully accepted by the user while required
criteria remain Failed, Blocked, or unverified, or while user acceptance is
still Pending unless the user has waived formal acceptance.

The final report must summarize:

- Implementation status.
- Criteria passed.
- Criteria failed.
- Criteria blocked or not run.
- User acceptance status.
- Manual verification still required.
- Known limitations and unresolved risks.

## 9. Changes

When approved task scope changes:

- Preserve the previous criterion history.
- Add or revise criteria with traceable explanations.
- Update the instruction record reference.
- Update corresponding automated tests.
- Re-run affected verification.