# eNuts `.project/` Summary

- **Updated:** 2026-12-20
- **Checkpoint:** local `development` (includes GOV-001 activity-audit work; push may be pending)
- **Purpose:** Agent map of `.project/` — orient here, then open only needed documents.

## 1. What `.project/` Is

`.project/` holds the governed collaboration system between the user and the
AI agent: how instructions are preserved, interpreted, accepted, implemented,
verified, and recorded; plus project standards, technical knowledge, and
issue tracking. Application source lives under `src/` (documented in `.docs/`).
Automated tests live under `.test/`.

## 2. How to Use This Summary

1. Read this file first when orienting to governance.
2. Select documents by task type using the tables and access order below.
3. Open only those paths. Do not read the entire `.project/` tree by default.
4. Treat the opened documents as authoritative for detail.
5. For implementation, still satisfy `.project/prerequisites.md` (inventory,
   build knowledge, standards, baseline tests, and the task’s own records).

## 3. Recommended Access Order

### Session orientation

1. `.project/summary.md` (this file)
2. Status snapshot below — open tracking docs only if they show activity
3. `.project/prerequisites.md` if implementation is likely

### New implementation task

1. This summary
2. Task directory under `.project/instructions/<task-id>-…/` and matching
   `.project/acceptanceCriteria/`
3. Per prerequisites: `inventory.md`, `buildKnowledge.md`, coding and
   documentation standards, then relevant source and `.docs/`
4. Maintain `activityLog.md` during work; write `finalReport.md` at completion

### Investigation only

1. This summary and any task instruction
2. `knownIssues.md`, `failuresAndBlocks.md`, and source as needed
3. Do not change application code unless the user authorizes implementation

### Documentation or governance-only task

1. This summary
2. `documentationStandards.md` and the specific rule under `rules/`
3. Target documents only

### Failure or blocker found

1. Record evidence in `failuresAndBlocks.md`
2. Wait for user disposition: Resolve / Ignore / Move to TODOs / Pending Discussion
3. Do not ignore or defer unilaterally

### Task completion

1. Verify acceptance criteria with evidence
2. Update activity log and write `finalReport.md`
3. Update inventory, build knowledge, `.docs/`, or tracking docs if required

## 4. Document Map

### Governance

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/summary.md` | This map; select what else to read | Orientation / document selection | `rules/summary.md` |
| `.project/readme.md` | Full governance principles and lifecycle | Need detailed authority or lifecycle rules | (self-governing) |
| `.project/prerequisites.md` | Mandatory preparation before implementation | Any implementation work | `rules/prerequisites.md` |

### Standards

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/codingStandards.md` | Naming and coding style | Writing or reviewing code | `rules/codingStandards.md` |
| `.project/documentationStandards.md` | Doc layout under `.docs/` and `.project/` | Writing or moving documentation | `rules/documentationStandards.md` |

### Knowledge

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/inventory.md` | Generated source and resource locator | Finding modules, symbols, assets | `rules/inventory.md` |
| `.project/buildKnowledge.md` | Verified architecture, lifecycle, lessons | Understanding how the system works | `rules/buildKnowledge.md` |
| `.project/themeSpecification.md` | Theme system requirements and behavior | UI / theme work | `rules/themeSpecification.md` |
| `.project/knownIssues.md` | Recognized technical issues and history | Known-problem investigation | `rules/knownIssues.md` |

### Tracking (dispositions are user-owned)

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/failuresAndBlocks.md` | Findings needing investigation or decision | New finding or review of open findings | `rules/failuresAndBlocks.md` |
| `.project/ignoredIssues.md` | Findings the user explicitly ignored | Checking ignored set | `rules/ignoredIssues.md` |
| `.project/todos.md` | Approved or explicitly deferred work | Planning deferred work | `rules/todos.md` |

### Task records

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/instructions/` | Per-task original instruction, interpretation, activity log, final report | Working a specific task | `rules/instructions.md` |
| `.project/acceptanceCriteria/` | Observable completion conditions (`AC-001`…) | Defining or checking done | `rules/acceptanceCriteria.md` |

Task directory shape:

```text
.project/instructions/<task-id>-<task-name>/
  README.md
  originalInstruction.md
  agentInterpretation.md
  activityLog.md
  finalReport.md
```

### Rules and templates

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/rules/` | Maintenance rules for each document type | Changing how a document is governed | `rules/readme.md` |
| `.project/templates/` | Starting formats for records and docs | Creating a new governed record | `rules/templates.md` |

## 5. Status Snapshot

- **Open instruction tasks:** `GOV-001-activity-audit` (complete; retained as example)
- **Failures / blocks:** no outstanding findings
- **TODOs:** none recorded
- **Ignored issues:** none recorded

## 6. Critical Behavioral Constraints (from governance)

- User owns direction, scope, material decisions, and issue disposition.
- Preserve original user wording; do not silently reinterpret.
- Distinguish explicit, agent-proposed, and user-approved criteria.
- Do not claim tests passed unless executed.
- Do not treat investigation as permission to implement.
- Do not ignore or defer findings without user decision.

## 7. Out of Scope for This Summary

- Application source (`src/`)
- Component documentation (`.docs/`)
- Tests (`.test/`)
- Full procedure text — use `readme.md`, `prerequisites.md`, and individual rules

## 8. Maintenance

When `.project/` structure, document roles, or this snapshot change
materially, refresh this file per `.project/rules/summary.md`.
Regenerate source inventory with `.scripts/updateInventory.py` only when
`src/` (or other inventoried assets) change — not for pure `.project/` edits.
