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

## 7. Completion Status

Use these statuses:

- **Proposed** — drafted by the agent, not yet approved where approval is
  required.
- **Approved** — accepted as the criterion for the task.
- **In Progress** — implementation or verification is underway.
- **Passed** — the criterion has been verified successfully.
- **Failed** — verification demonstrates that the criterion is not satisfied.
- **Blocked** — verification cannot proceed because of a documented blocker.
- **Not Applicable** — justified and explicitly explained.
- **Superseded** — replaced by a later approved criterion.

Do not mark a criterion as Passed without evidence.

## 8. Completion

A task must not be reported as fully accepted while required criteria remain
Failed, Blocked, or unverified.

The final report must summarize:

- Criteria passed.
- Criteria failed.
- Criteria blocked or not run.
- Manual verification still required.
- Known limitations and unresolved risks.

## 9. Changes

When approved task scope changes:

- Preserve the previous criterion history.
- Add or revise criteria with traceable explanations.
- Update the instruction record reference.
- Update corresponding automated tests.
- Re-run affected verification.