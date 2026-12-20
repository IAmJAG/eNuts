# Agent Interpretation — GOV-001-activity-audit

## Intended outcome

Make task activity and interaction auditing a first-class part of eNuts
project governance so future agents preserve:

- What the user requested and clarified
- What the agent understood
- What was decided (approved / rejected / deferred)
- What the agent did
- What evidence and verification resulted

## Task type

Documentation / Maintenance (governance framework only; no application code).

## Scope

In scope:

- Update `.project/readme.md` lifecycle to require activity logs and final reports
- Align task path naming to stable `<task-id>-<task-name>` (replace `agentSessionName`)
- Extend `.project/rules/instructions.md` with activity-log and final-report rules
- Extend `.project/rules/buildBrief.md` with response/action traceability
- Update `.project/templates/instructionRecord.md`
- Add `.project/templates/activityLog.md` and `.project/templates/finalReport.md`
- Update `.project/rules/templates.md` template index
- Create this task's own instruction, acceptance criteria, activity log, and final report

Out of scope:

- Application source changes under `src/`
- Changing issue disposition workflows beyond cross-references
- Automating inventory for `.project/` itself (inventory already excludes it)

## Explicit requirements

- Implement the recommended activity audit (section B of the prior analysis)
- User authorized implementation

## Inferred requirements

- Prefer meaningful state-transition events over full conversation transcripts
- Keep event IDs stable and append-only
- Final report is required when a task directory exists
- Exercise the new process on this governance task itself

## Ambiguities

None material after authorization. Policy details (what counts as a
"meaningful" event) are defined in the rules as guidance rather than a
hard machine checklist.

## Proposed acceptance criteria

See `.project/acceptanceCriteria/GOV-001-activity-audit.md`.
