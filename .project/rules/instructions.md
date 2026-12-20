# Instruction History Rules

This document governs `.project/instructions/`.

## 1. Purpose

The instructions directory is the historical record of work instructions
received by the agent.

It preserves both the user's original instruction and the agent's articulated
interpretation for comparison and audit.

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
    └── agentInterpretation.md
```

Use a stable task identifier. Do not reuse an identifier for unrelated work.

The task README should identify:

- Task ID and title.
- Task type.
- Date received.
- Related or superseding task IDs.
- Acceptance criteria document reference.
- Current task status, if known.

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

## 5. Amendments and History

Preserve the history of instructions.

When a user provides a correction or additional instruction:

- Preserve the original instruction.
- Record the new instruction as a separate, traceable addition.
- Update the interpretation without erasing its previous meaning.
- Identify which earlier requirements are superseded.
- Keep related task IDs connected.

Do not overwrite historical instructions merely to make the current
interpretation appear consistent.

## 6. Relationship with Acceptance Criteria

Task acceptance criteria must be stored separately under
`.project/acceptanceCriteria/`.

The instruction record must link to the corresponding acceptance criteria file.

An instruction record is not proof that its requirements have been implemented.

## 7. Accuracy

Do not invent user requirements.

Clearly distinguish:

- User-provided instructions.
- Agent interpretation.
- Agent-proposed criteria.
- User-approved decisions.
- Unresolved assumptions.

All paths are relative to the repository root.