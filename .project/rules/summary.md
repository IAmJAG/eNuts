# Project Summary Rules

This document governs `.project/summary.md`.

## 1. Purpose

`.project/summary.md` is the agent-oriented map of the entire `.project/`
directory.

It exists so that an agent can:

1. Understand what `.project/` is for without reading every file.
2. Know which document holds which class of information.
3. Open only the documents required for the current task.
4. Avoid treating indexes, templates, or empty tracking lists as mandatory
   deep reads.

The summary is a navigation and selection aid. It does not replace the
authoritative content of the documents it describes.

## 2. Authority

| Document | Role |
|---|---|
| `.project/summary.md` | Map and selection guide for `.project/` |
| Individual `.project/` documents | Authoritative content for their domain |
| `.project/rules/<name>.md` | How each governed document is maintained |

If the summary and a governed document disagree, the governed document wins.
Update the summary to restore consistency.

## 3. When to Read the Summary

Agents should read `.project/summary.md` early in a session or task when:

- Orienting to project governance for the first time in the session.
- Deciding which `.project/` documents apply to the current work.
- Checking whether open tasks, failures, TODOs, or known issues exist
  before opening those full documents.

After reading the summary, open only the specific documents needed for the
task. Do not read the entire `.project/` tree by default.

## 4. When to Update the Summary

Update `.project/summary.md` when:

- A governed document is added, removed, renamed, or moved.
- The purpose or disposition of a document category changes.
- A new top-level directory under `.project/` is introduced (for example
  `instructions/` or `acceptanceCriteria/` becoming active).
- The recommended access pattern for agents changes.
- Open-work counts or pointers in the summary become materially wrong
  (for example “no open TODOs” when TODOs exist).

Do not update the summary for routine edits inside a document that do not
change its role, location, or selection criteria.

## 5. How the Agent Must Summarize `.project/`

When creating or refreshing the summary, follow this process.

### 5.1 Enumerate

List every top-level file and directory under `.project/`.

Do not invent entries. If a path does not exist, do not describe it as
present. Directories such as `instructions/` or `acceptanceCriteria/` may
exist only when they contain real records.

### 5.2 Classify

Assign each item to one category:

| Category | Meaning |
|---|---|
| Governance | How work is authorized, traced, and completed |
| Standards | Coding, documentation, and related conventions |
| Knowledge | Inventory, build knowledge, theme, known issues |
| Tracking | Failures, ignored issues, TODOs |
| Task records | Instructions, acceptance criteria, activity, reports |
| Rules | Maintenance rules for the above |
| Templates | Starting formats for records and documentation |

### 5.3 Describe for selection

For each item, record only:

- Path (repository-root-relative).
- One-sentence purpose.
- When an agent should open it.
- When an agent should not open it (if useful).
- Governing rule path, when one exists.

Do not paste long excerpts from the source documents into the summary.

### 5.4 State access order

Include a short recommended read order for common situations:

- Session start / orientation.
- New implementation task.
- Investigation-only task.
- Documentation-only task.
- Failure or blocker found.
- Task completion.

### 5.5 Record status snapshot

Where practical, include a brief status snapshot:

- Open instruction tasks (IDs only).
- Whether failures/blocks have pending findings.
- Whether TODOs or ignored issues have entries.
- Last summary update date and commit or checkpoint if known.

Status lines must be factual. If unknown, say unknown.

### 5.6 Keep it short

Prefer a summary that an agent can read in one pass.

Target: complete enough to select documents; not a substitute for
`readme.md`, `prerequisites.md`, or domain documents.

## 6. What the Summary Must Not Do

- Must not duplicate full governance procedures from `readme.md`.
- Must not duplicate coding rules from `codingStandards.md`.
- Must not replace `inventory.md` as the source locator.
- Must not mark agent-proposed process as user-approved policy without
  authorization.
- Must not instruct agents to skip mandatory prerequisites for
  implementation work; it may only help them choose which documents to open
  after or among those requirements.
- Must not list private reasoning or conversation transcripts.

## 7. Relationship to Prerequisites and Inventory

- `.project/prerequisites.md` remains mandatory preparation for
  implementation.
- `.project/inventory.md` remains the generated source/resource locator
  and excludes `.project/` itself by design.
- `.project/summary.md` maps `.project/` only. It does not inventory
  application source.

After orientation via the summary, implementation work still follows
prerequisites, including reading inventory and other mandatory documents
as applicable.

## 8. Template

Use `.project/templates/projectSummary.md` as the starting structure.

Adapt sections if a category is empty, but keep path accuracy and the
access-order guidance.

## 9. Consistency Checks

When updating the summary:

1. Verify every listed path exists (or is explicitly marked as
   create-on-demand).
2. Verify every governed document’s rule link points at an existing
   rules file when a rule is claimed.
3. Verify `rules/readme.md` still indexes the summary rule if this rule
   is part of the published index.
4. Ensure open-task and tracking snapshots match the actual tracking
   documents at update time.
