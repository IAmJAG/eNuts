# Agent Operating Map Rules

This document governs .project/agentOperatingMap.md.

## 1. Purpose

The agent operating map translates project governance into task-oriented
actions. It helps an agent determine what to inspect, which prerequisites
and domain rules apply, how to verify a change, and which project records
may need updating.

It is an operational routing guide, not a replacement for authoritative
requirements.

## 2. Authority and Relationship

| Document | Responsibility |
|---|---|
| .project/summary.md | Explains what .project/ contains and which documents to open |
| .project/agentOperatingMap.md | Routes task types to required actions, inspections, and updates |
| .project/prerequisites.md | Defines mandatory preparation and readiness gates |
| Individual standards, specifications, and rules | Define binding domain requirements |
| Task records and verification evidence | Preserve what was requested, done, and demonstrated |

The operating map must not override user instructions, prerequisites,
standards, specifications, or individual rules. If a conflict is found,
follow the authoritative source and update the map to remove the conflict.

## 3. When to Read

Agents must read the operating map after .project/summary.md when:

- Starting a task that may mutate application source, tests, configuration,
  documentation, or governance.
- Planning a bug fix, feature, refactor, interface, data, UI, build, or
  configuration change.
- Investigating or reviewing a change where required evidence or the
  authorization boundary needs to be selected.

A simple conversational question that does not involve project changes
does not require a full operating-map read unless needed for accuracy.

## 4. Required Content

The map must maintain:

1. Orientation, operation, readiness, authority, and evidence layers.
2. A universal workflow from instruction classification through reporting.
3. A mutation-routing matrix covering recurring task types.
4. Cross-cutting inspection concerns relevant to eNuts architecture.
5. Stop/clarify/escalate conditions that preserve user authority.
6. Links to authoritative prerequisites, rules, standards, and records.

The map should state actions and selection criteria, not reproduce full
domain procedures.

## 5. Routing and Applicability

- Classify mixed tasks into all applicable categories.
- Apply the universal workflow to every task, adapting steps to scope.
- Apply category-specific inspection and verification from the routing matrix.
- Mark a step not applicable only with a concise reason when omission affects
  readiness, evidence, or the final report.
- Do not require unrelated application analysis for documentation-only work.
- Do not require implementation readiness for investigation-only work.
- If investigation or documentation work expands into implementation,
  apply .project/prerequisites.md before implementation begins.
- Reading this map does not authorize code mutation or issue disposition.

## 6. Maintenance Triggers

Review and update the operating map when:

- A recurring task category or material workflow is introduced.
- An architecture boundary changes required inspection or verification.
- A prerequisite, standard, specification, or rule is added, removed,
  renamed, or materially changed.
- A repeated failure demonstrates a missing inspection or verification step.
- The map contains a stale path, incorrect instruction, or contradicted
  technical assumption.

Routine source changes do not automatically require a map edit.

## 7. Update Procedure

When maintaining the map:

1. Read this rule and the current .project/agentOperatingMap.md.
2. Verify proposed instructions against current prerequisites, standards,
   rules, inventory, BuildKnowledge, and relevant source where applicable.
3. Preserve the distinction between mandatory requirements and recommended
   routing guidance.
4. Prefer links to authoritative documents over duplicated procedure text.
5. Update .project/summary.md if the map's role, location, or access order
   changes.
6. Update .project/prerequisites.md, .project/readme.md, the rules index,
   and template index when their access instructions or indexes are affected.
7. Update .project/templates/agentOperatingMap.md if the reusable structure
   changes.
8. Verify every referenced path and cross-reference.
9. Record the governance change in its task activity log and final report.

## 8. Consistency Checks

Before completing a map update, verify:

- The map does not weaken any mandatory prerequisite or governing rule.
- Investigation-only work remains separate from implementation authorization.
- User-owned decisions and issue dispositions remain user-controlled.
- Task-specific routes do not prescribe irrelevant work.
- All linked files exist.
- The summary, prerequisites, governance overview, rule index, and template
  index consistently identify the operating map.
- No application inventory regeneration is claimed for a .project/-only
  change.
