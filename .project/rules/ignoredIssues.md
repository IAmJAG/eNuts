# Ignored Know Issues Rules

This document governs `.project/ignoredKnowIssues.md`.

## Purpose

Preserve known issues that the user has explicitly decided to ignore.

An ignored issue is not necessarily fixed. It remains part of the project's
historical and technical context.

## Entry Requirements

Each entry must preserve:

- Original finding ID.
- Original finding and evidence.
- Affected component or workflow.
- User's ignore decision.
- Known consequences and accepted risks.
- Conditions that would justify reconsideration.
- Link to the original failure or blocker record.

Use the ignored-issue template in
`.project/templates/ignoredIssue.md`.

## Authority

The agent must not independently decide to ignore a finding.

Only move a finding here after the user explicitly selects Ignore.

Do not delete or rewrite the original finding's evidence.

## Reconsideration

An ignored issue may be reopened if:

- The user requests it.
- New evidence changes its impact.
- A related change makes the issue relevant again.
- The documented reconsideration condition occurs.

Preserve the previous ignore decision and record the reason for reopening.