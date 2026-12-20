# Failures and Blocks Rules

This document governs `.project/failuresAndBlocks.md`.

## Purpose

Record failures, blockers, and findings requiring investigation or discussion.

This document is not an agent task queue.

## Reporting

Each finding must contain:

- Unique ID.
- Finding or blocker title.
- Description and affected area.
- Supporting evidence.
- Reproduction details where applicable.
- Expected and actual behavior when relevant.
- Suspected cause, clearly distinguished from verified facts.
- Impact and relevant risks.
- Current Action.

Use the corresponding failure or blocker template in
- `.project/templates/failureReport.md`
- `.project/templates/blockerReport.md`

## Action Values

- `Pending Discussion`
- `Resolve`
- `Ignore`
- `Move to TODOs`

The agent records findings and evidence. The user determines the disposition.

Do not change the Action field without user direction.

## Moving Findings

When the user selects:

- **Resolve:** address the finding according to the approved scope.
- **Ignore:** preserve the finding and transfer its record to
  `.project/ignoredIssues.md`.
- **Move to TODOs:** create a linked TODO entry in `.project/todos.md`.

Preserve the original finding ID and references when moving a record.

Do not silently delete findings.

## Accuracy

Separate observed facts from suspected causes.

Record actual test results and evidence. Do not claim a failure was resolved
without verification.

If there are no current findings, state that explicitly.