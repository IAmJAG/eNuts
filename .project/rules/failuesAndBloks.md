# Failures and Blocks

This document records failures, blockers, and points requiring investigation or discussion.

**This is not an agent task queue.**

The implementer records the finding and supporting evidence. The `Action` field records the user's decision about what should happen to the finding.

The implementer must not choose a disposition on the user's behalf.

## Report Item Format

### [Short finding title]

- **Finding:** What failed, is blocked, or needs investigation.
- **Affected area:** Relevant module, feature, workflow, or phase.
- **Evidence:** Reproduction steps, logs, test output, code path, or other concrete evidence. State when evidence is incomplete.
- **Discussion:** Why it matters, impact, uncertainty, and any options worth discussing.
- **Action:** `Pending Discussion`

## Action Values

- **Pending Discussion** — no user decision has been made.
- **Resolve** — the user decided the finding should be addressed.
- **Ignore** — the user decided no further action is required.
- **Move to TODOs** — the user decided to defer the finding to the project's TODO system.

Only update `Action` in accordance with the user's decision.

When moving an item to TODOs, use the existing repository TODO convention. Do not invent a new system.

## Reporting Rules

- Prefer reproducible evidence over speculation.
- Separate observed facts from suspected causes.
- Record severity and impact when meaningful, but do not use severity to decide the user's action.
- Do not delete an item merely because it is inconvenient or unresolved.
- Retain enough history to explain the resolution of an item.
- If there are no current findings, write `No outstanding findings.`

---

## Findings

No outstanding findings.