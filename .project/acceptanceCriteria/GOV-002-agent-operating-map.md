# Acceptance Criteria — GOV-002-agent-operating-map

- **Task:** Design and integrate the agent operating map
- **Instruction:** .project/instructions/GOV-002-agent-operating-map/
- **Criteria status:** Proposed
- **Verification status:** Partially verified
- **User acceptance:** Pending

## Criteria

### AC-001 — Operational map exists

- **Requirement:** .project/agentOperatingMap.md defines the operating model, universal workflow, mutation routing, cross-cutting checks, and stop/clarify conditions.
- **Origin:** Agent-proposed from the user's request.
- **Verification:** Manual document inspection.
- **Status:** Passed in the prepared bundle; repository application pending.
- **Evidence:** agentOperatingMap.md in the supplied bundle.

### AC-002 — Maintenance rule and template exist

- **Requirement:** A governing rule and reusable template exist for the operating map.
- **Origin:** Agent-proposed.
- **Verification:** File presence and content inspection.
- **Status:** Passed in the prepared bundle; repository application pending.
- **Evidence:** rules/agentOperatingMap.md and templates/agentOperatingMap.md.

### AC-003 — Summary and prerequisites route agents to the map

- **Requirement:** .project/summary.md identifies the map and access order; .project/prerequisites.md directs agents to read it before implementation.
- **Origin:** Agent-proposed.
- **Verification:** Installer replacement anchors and post-application inspection.
- **Status:** Blocked pending installer application.
- **Evidence:** Installer included in bundle.

### AC-004 — Governance and indexes integrate the map

- **Requirement:** .project/readme.md, .project/rules/summary.md, .project/rules/readme.md, .project/rules/templates.md, and .project/templates/projectSummary.md identify the map, its authority boundary, and its maintenance rule/template as applicable.
- **Origin:** Agent-proposed.
- **Verification:** Installer replacement anchors and post-application inspection.
- **Status:** Blocked pending installer application.
- **Evidence:** Installer included in bundle.

### AC-005 — No application source or inventory changes

- **Requirement:** The task changes governance documentation only and does not regenerate the source inventory.
- **Origin:** Agent-proposed from task scope.
- **Verification:** Changed-file review after application.
- **Status:** Not verified against repository because no remote write was possible.
- **Evidence:** No repository changes were made by the connected integration.

## Completion Summary

- **Implementation status:** Prepared for application; repository integration blocked
- **Passed:** AC-001, AC-002 (bundle content only)
- **Failed:** none
- **Blocked:** AC-003, AC-004
- **Not Verified:** AC-005
- **Not Applicable:** Application tests; no application code changes
- **User acceptance:** Pending
