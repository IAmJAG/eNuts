# Acceptance Criteria — GOV-001-activity-audit

- **Task:** Add task activity log and final report to project governance
- **Instruction:** `.project/instructions/GOV-001-activity-audit/`
- **Criteria status:** Proposed (agent-proposed; overall recommendation user-authorized)
- **Verification status:** Verified
- **User acceptance:** Pending

Implementation may be complete while user acceptance remains Pending.

## Criteria

### AC-001 — Activity log required in task structure

- **Requirement:** `.project/rules/instructions.md` defines `activityLog.md` as part of each task directory and specifies when to record events, required fields, and append-only stable event IDs.
- **Origin:** Agent-proposed (from authorized recommendation).
- **Rationale:** Closes the interaction-audit gap.
- **Verification:** Manual (document inspection).
- **Tests:** Not applicable (governance documentation).
- **Status:** Passed.
- **Evidence:** `.project/rules/instructions.md` §5; task dir includes `activityLog.md`.

### AC-002 — Final report required in task structure

- **Requirement:** `.project/rules/instructions.md` and `.project/readme.md` require `finalReport.md` with acceptance status, verification evidence, documentation updates, risks, and open decisions.
- **Origin:** Agent-proposed.
- **Rationale:** Durable outcome record beyond the chat reply.
- **Verification:** Manual (document inspection).
- **Tests:** Not applicable.
- **Status:** Passed.
- **Evidence:** `.project/rules/instructions.md` §6; `.project/readme.md` §3.6; `finalReport.md` present.

### AC-003 — Templates exist

- **Requirement:** `.project/templates/activityLog.md` and `.project/templates/finalReport.md` exist and are listed in `.project/rules/templates.md`.
- **Origin:** Agent-proposed.
- **Rationale:** Consistent starting formats for future tasks.
- **Verification:** Manual (file presence and templates index).
- **Tests:** Not applicable.
- **Status:** Passed.
- **Evidence:** Files present; indexed in `rules/templates.md`.

### AC-004 — Stable task-ID path convention

- **Requirement:** Governance documents use `<task-id>-<task-name>` for instruction and acceptance-criteria paths; `agentSessionName` is no longer the documented convention.
- **Origin:** Agent-proposed.
- **Rationale:** One authoritative naming scheme.
- **Verification:** Manual search.
- **Tests:** Not applicable.
- **Status:** Passed.
- **Evidence:** Command: `rg -n "agentSessionName" .project/rules/ .project/readme.md .project/prerequisites.md .project/templates/ --glob '*.md'` → no matches (2026-12-20).

### AC-005 — Build brief and instruction record templates updated

- **Requirement:** `.project/rules/buildBrief.md` requires activity-log and final-report traceability; `.project/templates/instructionRecord.md` links activity log and final report.
- **Origin:** Agent-proposed.
- **Rationale:** Agents following build briefs inherit the audit requirements.
- **Verification:** Document inspection.
- **Tests:** Not applicable.
- **Status:** Passed.
- **Evidence:** `rules/buildBrief.md` §6–8; `templates/instructionRecord.md` header fields.

### AC-006 — This task demonstrates the new structure

- **Requirement:** `GOV-001-activity-audit` has README, originalInstruction, agentInterpretation, activityLog, finalReport, and a matching acceptance-criteria file.
- **Origin:** Agent-proposed.
- **Rationale:** First live example of the process.
- **Verification:** Directory and file presence.
- **Tests:** Not applicable.
- **Status:** Passed.
- **Evidence:** `.project/instructions/GOV-001-activity-audit/` and `.project/acceptanceCriteria/GOV-001-activity-audit.md`.

## Verification Gaps

No automated tests apply to pure governance markdown. Verification is by
document inspection and reproducible path searches (commands recorded above
and in the final report).

## Completion Summary

- **Implementation status:** Complete
- **Passed:** AC-001 through AC-006
- **Failed:** none
- **Blocked:** none
- **Not Verified:** none
- **Not Applicable:** automated application tests
- **User acceptance:** Pending

## Related Documents

- Original instruction: `.project/instructions/GOV-001-activity-audit/originalInstruction.md`
- Agent interpretation: `.project/instructions/GOV-001-activity-audit/agentInterpretation.md`
- Activity log: `.project/instructions/GOV-001-activity-audit/activityLog.md`
- Final report: `.project/instructions/GOV-001-activity-audit/finalReport.md`
