# Acceptance Criteria Guidelines

Structure, derivation rules, testability requirements, and the obligation to include a concrete programmatic test plan for each criterion.

## 1. Purpose

Acceptance criteria define the conditions under which a requirement, feature, or change is considered complete. They bridge requirements (what must be done) and verification (proof that it was done correctly).

## 2. Location

Acceptance criteria for a Kilo session live in:

```
.project/instructions/<kilo-session-name>/acceptance-criteria.md
```

This is the third mandatory file inside each session folder.

## 3. Structure

Each acceptance-criteria document must contain:

1. **Session Reference** — The Kilo session name and, if applicable, the parent worktree or branch.
2. **Criteria List** — Numbered items (AC-001, AC-002, ...), each tied to one or more requirement IDs (FR-### / NFR-###).
3. **Programmatic Test Plan** — For each criterion, a concrete, executable test plan that can be run to verify the criterion.
4. **Verification Status** — Per criterion: `pass`, `fail`, `blocked`, or `not-run`.
5. **References** — Links to the source requirement document, `kb/kw/` slices, and test files.

## 4. Derivation Rules

Every acceptance criterion must:

- Be derived from a specific requirement (FR-### or NFR-###) in the linked requirement document.
- Be independently testable — a criterion that cannot be programmatically verified must be marked as `blocked` with a justification.
- Reference the target `KW_ID` or standard ID it validates against.
- Be unambiguous: pass/fail must be determinable without subjective judgment.

## 5. Testability Requirements

Each criterion must include a programmatic test plan with:

- **Test command or script** — How to execute the check (e.g., `pytest <path>`, `python .scripts/updateInventory.py --validate`, a JSON schema validation).
- **Expected result** — What a passing outcome looks like (exit code, output pattern, file existence, JSON field value).
- **Evidence artifact** — Where test output is recorded (e.g., `.project/instructions/<session>/test-results/`).
- **Automation level** — `automated` (runs in CI/test suite), `semi-automated` (requires manual trigger), or `manual` (human verification only).

A criterion marked `manual` must justify why automation is not feasible.

## 6. Obligation: Programmatic Test Plan

Every acceptance criterion **must** include a concrete programmatic test plan. Criteria without a test plan are considered incomplete and must not be marked `pass`.

The test plan must be sufficient that an independent engineer could execute it and reproduce the same pass/fail result.

## 7. Verification Status Lifecycle

- `not-run` — Criterion defined but test not yet executed.
- `pass` — Test executed and all expected results observed.
- `fail` — Test executed and at least one expected result not observed.
- `blocked` — Criterion cannot be tested yet (dependency missing, automation not feasible, environment limitation).

## 8. Feedback to KB

When a criterion's test result is recorded, the outcome must feed back into:

- `kb/kw/` — Update the affected slice's verification status (`verified` → `drifted` if code contradicts docs).
- `agentKBOperationMap.json` — Update assertions derived from the operation (e.g., `code_matches_docs` becomes false on drift).

See `test-result.md` for the result recording format.