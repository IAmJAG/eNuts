# eNuts `.project/` Summary

- **Updated:** YYYY-MM-DD
- **Checkpoint:** <commit or unknown>
- **Purpose:** Agent map of `.project/` — orient here, then open only needed documents.

## 1. What `.project/` Is

One short paragraph: governed collaboration between user and agent;
traceable instructions, standards, knowledge, and tracking. Not application
source (that is `src/`, documented under `.docs/`).

## 2. How to Use This Summary

1. Read this file first when orienting to governance.
2. Select documents by task type using the tables below.
3. Open only those paths. Do not read the entire `.project/` tree by default.
4. Treat linked documents as authoritative when detail is required.
5. For implementation, still satisfy `.project/prerequisites.md`.

## 3. Recommended Access Order

### Session orientation

1. `.project/summary.md` (this file)
2. `.project/prerequisites.md` (if implementation may occur)
3. Open tracking docs only if the snapshot below shows activity

### New implementation task

1. This summary
2. Matching task under `.project/instructions/` and acceptance criteria
3. `.project/inventory.md`, `.project/buildKnowledge.md`, standards as required by prerequisites
4. Relevant `.docs/` and source

### Investigation only

1. This summary
2. Task instruction if any
3. `knownIssues.md` / `failuresAndBlocks.md` / source as needed
4. Do not implement unless authorized

### Failure or blocker found

1. Record under `.project/failuresAndBlocks.md` (user decides disposition)
2. Do not move to ignored/TODOs without user decision

### Task completion

1. Acceptance criteria status
2. Activity log and final report in the task directory
3. Update knowledge/docs/inventory if required

## 4. Document Map

### Governance

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/readme.md` | Full governance lifecycle | Need detailed authority/lifecycle rules | (self-governing) |
| `.project/prerequisites.md` | Mandatory prep before implementation | Any implementation work | `rules/prerequisites.md` |
| `.project/summary.md` | This map | Orientation / document selection | `rules/summary.md` |

### Standards

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/codingStandards.md` | Naming and coding style | Writing or reviewing code | `rules/codingStandards.md` |
| `.project/documentationStandards.md` | Doc locations and maintenance | Writing or moving docs | `rules/documentationStandards.md` |

### Knowledge

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/inventory.md` | Generated source/resource index | Locating code or assets | `rules/inventory.md` |
| `.project/buildKnowledge.md` | Verified architecture and lessons | Understanding how the app works | `rules/buildKnowledge.md` |
| `.project/themeSpecification.md` | Theme system behavior | UI/theme work | `rules/themeSpecification.md` |
| `.project/knownIssues.md` | Recognized technical issues | Investigating known problems | `rules/knownIssues.md` |

### Tracking

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/failuresAndBlocks.md` | Findings needing disposition | New failure/blocker or review | `rules/failuresAndBlocks.md` |
| `.project/ignoredIssues.md` | User-ignored findings | Checking ignored set | `rules/ignoredIssues.md` |
| `.project/todos.md` | Approved/deferred work | Planning deferred work | `rules/todos.md` |

### Task records

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/instructions/` | Original request, interpretation, activity, final report | Working a specific task | `rules/instructions.md` |
| `.project/acceptanceCriteria/` | Verifiable completion conditions | Defining or checking done | `rules/acceptanceCriteria.md` |

### Rules and templates

| Path | Purpose | Open when | Rule |
|---|---|---|---|
| `.project/rules/` | How each document type is maintained | Changing governance docs | `rules/readme.md` |
| `.project/templates/` | Record and doc starting formats | Creating a new record | `rules/templates.md` |

## 5. Status Snapshot

- **Open instruction tasks:** <none | list task IDs>
- **Failures / blocks:** <none pending | see failuresAndBlocks.md>
- **TODOs:** <none | see todos.md>
- **Ignored issues:** <none | see ignoredIssues.md>

## 6. Out of Scope for This Summary

- Application source under `src/`
- Component docs under `.docs/`
- Tests under `.test/`
- Full procedure text (see `readme.md` and individual rules)

## 7. Maintenance Note

Refresh this summary when `.project/` structure, document roles, or the
status snapshot change materially. See `.project/rules/summary.md`.
