# Know Issues Rules

This document governs `.project/knowIssues.md`.

## Purpose

Maintain recognized technical issues, their investigation history, known
causes, resolutions, and remaining limitations.

This document is a maintained technical reference. It is not a task queue
or a replacement for active investigation records.

## Entry Requirements

Each issue should identify, where applicable:

- Issue title or identifier.
- Affected component or subsystem.
- Description of the issue.
- Observable behavior and impact.
- Supporting evidence and reproduction details.
- Root-cause analysis.
- Resolution or mitigation details.
- Verification evidence.
- Current status.
- Remaining limitations or follow-up requirements.

Use the existing document structure where practical. Do not rewrite
historical entries merely to conform to a new format.

## Accuracy and Evidence

- Distinguish observed behavior from suspected causes.
- Identify assumptions and unverified explanations.
- Do not present a suspected root cause as verified.
- Record relevant source locations and technical context.
- Do not claim an issue is fixed without supporting verification.
- Preserve relevant historical investigation and resolution details.

## Status

Use status values consistently:

- `Open` — the issue remains unresolved.
- `Mitigated` — a workaround or partial mitigation exists, but the issue
  requires further verification or remains relevant.
- `Fixed` — a resolution has been implemented and verified.

Do not mark an issue Fixed solely because a proposed correction was made.

## Relationship to Other Records

Keep the responsibilities of related documents distinct:

- `failuresAndBlocks.md` records findings requiring investigation,
  discussion, or a user-directed disposition.
- `knowIssues.md` maintains recognized technical issues and their
  accumulated technical context.
- `ignoredKnowIssues.md` preserves findings the user explicitly decided
  to ignore.
- `todos.md` records approved or explicitly deferred future work.

Do not automatically copy every failure or blocker into know issues.

Promote an investigation finding into `knowIssues.md` when it has been
recognized as a continuing technical issue or when its verified technical
history needs to be maintained.

Preserve references between related records when applicable.

## Maintenance

Review relevant entries when:

- An affected component changes.
- New evidence changes the understanding of an issue.
- A mitigation or resolution is implemented.
- Verification changes the issue's status.
- A previously resolved issue reappears.

Preserve historical context when updating an entry.

Do not silently delete known issues. Remove or archive an entry only with
user direction.

## Accuracy of the Document

The document must reflect the current known state of each issue.

If an issue has not been re-verified after relevant implementation changes,
state that limitation rather than assuming its previous status remains valid.