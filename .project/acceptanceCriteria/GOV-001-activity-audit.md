# Acceptance Criteria — GOV-001-activity-audit

- **Task:** Add task activity log and final report to project governance
- **Instruction:** `.project/instructions/GOV-001-activity-audit/`
- **Status:** Proposed (agent-proposed; user authorized overall recommendation)

## Criteria

### AC-001 — Activity log required in task structure

- **Requirement:** `.project/rules/instructions.md` defines `activityLog.md` as part of each task directory and specifies when to record events, required fields, and append-only stable event IDs.
- **Origin:** Agent-proposed (from authorized recommendation).
- **Rationale:** Closes the interaction-audit gap.
- **Verification:** Document inspection.
- **Tests:** Not applicable (governance documentation).
- **Status:** Passed.

### AC-002 — Final report required in task structure

- **Requirement:** `.project/rules/instructions.md` and `.project/readme.md` require `finalReport.md` with acceptance status, verification evidence, documentation updates, risks, and open decisions.
- **Origin:** Agent-proposed.
- **Rationale:** Durable outcome record beyond the chat reply.
- **Verification:** Document inspection.
- **Tests:** Not applicable.
- **Status:** Passed.

### AC-003 — Templates exist

- **Requirement:** `.project/templates/activityLog.md` and `.project/templates/finalReport.md` exist and are listed in `.project/rules/templates.md`.
- **Origin:** Agent-proposed.
- **Rationale:** Consistent starting formats for future tasks.
- **Verification:** File presence and templates index.
- **Tests:** Not applicable.
- **Status:** Passed.

### AC-004 — Stable task-ID path convention

- **Requirement:** Governance documents use `<task-id>-<task-name>` for instruction and acceptance-criteria paths; `agentSessionName` is no longer the documented convention.
- **Origin:** Agent-proposed (consistency fix from the same review).
- **Rationale:** One authoritative naming scheme.
- **Verification:** Search of `.project/` for `agentSessionName` returns no matches; path examples use task IDs.
- **Tests:** Not applicable.
- **Status:** Passed.

### AC-005 — Build brief and instruction record templates updated

- **Requirement:** `.project/rules/buildBrief.md` requires activity-log and final-report traceability; `.project/templates/instructionRecord.md` links activity log and final report.
- **Origin:** Agent-proposed.
- **Rationale:** Agents following build briefs inherit the audit requirements.
- **Verification:** Document inspection.
- **Tests:** Not applicable.
- **Status:** Passed.

### AC-006 — This task demonstrates the new structure

- **Requirement:** `GOV-001-activity-audit` has README, originalInstruction, agentInterpretation, activityLog, finalReport, and a matching acceptance-criteria file.
- **Origin:** Agent-proposed.
- **Rationale:** First live example of the process.
- **Verification:** Directory and file presence.
- **Tests:** Not applicable.
- **Status:** Passed.

## Verification Gaps

No automated tests apply to pure governance markdown. Verification is by
document inspection and path consistency checks.

## Completion Summary

- **Passed:** AC-001, AC-002, AC-003, AC-004, AC-005, AC-006
- **Failed:** none
- **Blocked:** none
- **Not Verified:** none
- **Not Applicable:** automated unit/integration tests

## Related Documents

- Original instruction: `.project/instructions/GOV-001-activity-audit/originalInstruction.md`
- Agent interpretation: `.project/instructions/GOV-001-activity-audit/agentInterpretation.md`
- Activity log: `.project/instructions/GOV-001-activity-audit/activityLog.md`
- Final report: `.project/instructions/GOV-001-activity-audit/finalReport.md`
