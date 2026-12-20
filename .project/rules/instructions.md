# Instruction History Rules

This document governs `.project/instructions/`.

## 1. Purpose

The instructions directory is the historical record of work instructions
received by the agent.

It preserves:

- The user's original instruction.
- The agent's articulated interpretation.
- A chronological activity log of meaningful task events.
- A final report summarizing outcomes and evidence.

It may contain instructions for:

- Builds.
- Corrections.
- Enhancements.
- Refactoring.
- Maintenance.
- Investigations.
- Documentation and testing.
- Other project changes.

## 2. Task Organization

Create one task directory for each independently identifiable instruction
or task.

Recommended structure:

```text
instructions/
└── <task-id>-<task-name>/
    ├── README.md
    ├── originalInstruction.md
    ├── agentInterpretation.md
    ├── activityLog.md
    └── finalReport.md
```

Use a stable task identifier. Do not reuse an identifier for unrelated work.

Naming convention:

- Prefer `TASK-NNN-short-name` or a domain prefix such as `GOV-001-…`,
  `FIX-001-…`, when that improves navigation.
- The same task identifier must be used for the matching acceptance
  criteria document under `.project/acceptanceCriteria/`.

The task README should identify:

- Task ID and title.
- Task type.
- Date received.
- Related or superseding task IDs.
- Acceptance criteria document reference.
- Activity log and final report references.
- Current task status, if known.

Do not create `.project/instructions/` merely because this rule exists.
Create the directory when the first real instruction record is stored.

## 3. Original Instruction

`originalInstruction.md` must preserve the user's instruction as received.

Requirements:

- Do not paraphrase, summarize, correct, or silently reorganize it.
- Preserve wording, lists, comments, and meaningful formatting.
- If the instruction originated in another file or format, retain the original
  artifact when practical and identify its source.
- If exact preservation is impossible, explain what was transcribed or omitted.
- Do not replace an earlier instruction with a later correction.

The original instruction is the audit reference.

## 4. Agent Interpretation

`agentInterpretation.md` contains the agent's articulated understanding.

It should identify, where applicable:

- Intended outcome.
- Task type.
- Scope.
- Affected components.
- Constraints and exclusions.
- Dependencies.
- Explicit requirements.
- Inferred requirements.
- Ambiguities and unresolved questions.
- Proposed acceptance criteria.
- Potential risks.

The interpretation must not present assumptions as user-approved decisions.

## 5. Activity Log

`activityLog.md` is an append-only chronological journal of meaningful
task events.

### 5.1 Purpose

The activity log preserves the relationship between:

- User requests, clarifications, and decisions.
- The agent's articulated understanding of those inputs.
- Actions the agent planned and performed.
- Verification outcomes and status changes.

It is not a transcript of every message and not a dump of private reasoning.

### 5.2 When to record

Record an entry at meaningful state transitions, including:

- Task received and initial interpretation written.
- User clarifications, corrections, or scope decisions.
- Material assumptions proposed or approved/rejected.
- Implementation phases started or completed.
- Tests created, executed, passed, failed, or blocked.
- Failures or blockers recorded.
- Documentation or knowledge updates that affect the task outcome.
- Task status changes and final report publication.

Do not record every trivial read, every tool probe, or every conversational
sentence. Prefer events that change understanding, scope, decisions,
implementation, verification, or status.

### 5.3 Event content

Each event should use a stable ID within the task (`ACT-001`, `ACT-002`, …)
and record, where applicable:

- Timestamp.
- Actor (User, Agent, or Tool).
- Event type (Instruction, Clarification, Decision, Interpretation,
  Action, Verification, Report, Status change, Other).
- Source (message, prior event, or related record).
- User input (exact wording when a new instruction or decision is relevant).
- Agent interpretation of that input or state.
- Decision status (Proposed, Approved, Rejected, Superseded, Unresolved,
  Not applicable).
- Action performed or planned.
- Target files, components, or resources.
- Result, including failures.
- Evidence links (diffs, test results, logs, related records).
- Related acceptance criteria, finding, or TODO identifiers.

Do not renumber earlier events. Append new events only.

Use the template in `.project/templates/activityLog.md`.

## 6. Final Report

`finalReport.md` is the task's durable summary of outcome and evidence.

It must distinguish:

1. Completed implementation.
2. Acceptance criteria passed, failed, blocked, or not verified.
3. Tests executed and their results.
4. Tests not executed and reasons.
5. Documentation and knowledge updates.
6. Remaining risks and limitations.
7. Decisions still requiring user attention.

The final report must link back to the original instruction, interpretation,
acceptance criteria, activity log, and verification records.

A conversational completion message is not a substitute for the final report
when a task directory exists.

Use the template in `.project/templates/finalReport.md`.

## 7. Amendments and History

Preserve the history of instructions.

When a user provides a correction or additional instruction:

- Preserve the original instruction.
- Record the new instruction as a separate, traceable addition.
- Update the interpretation without erasing its previous meaning.
- Identify which earlier requirements are superseded.
- Keep related task IDs connected.
- Append an activity-log event for the clarification or decision.

Do not overwrite historical instructions merely to make the current
interpretation appear consistent.

## 8. Relationship with Acceptance Criteria

Task acceptance criteria must be stored separately under
`.project/acceptanceCriteria/`.

The instruction record must link to the corresponding acceptance criteria file.

An instruction record is not proof that its requirements have been implemented.

## 9. Accuracy

Do not invent user requirements.

Clearly distinguish:

- User-provided instructions.
- Agent interpretation.
- Agent-proposed criteria.
- User-approved decisions.
- Unresolved assumptions.

All paths are relative to the repository root.
