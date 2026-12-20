# Implementation Prerequisites

**Do not begin implementation until all mandatory prerequisites are completed.**

Task-specific prerequisites may extend these requirements but must not
remove or weaken them.

## 1. Establish the Baseline

- Confirm repository, target branch, and current commit.
- Compare against the last recorded checkpoint when available.
- Review relevant intervening changes.
- Preserve existing user work.
- Do not fabricate a commit or baseline.
- If the baseline cannot be inspected, state the limitation.

## 2. Read Mandatory Documentation

Before source-code search, read:

1. `.project/inventory.md`
2. `.project/buildKnowledge.md`
3. `.project/codingStandards.md`
4. `.project/documentationStandards.md`
5. `.project/prerequisites.md`
6. The applicable task instruction and acceptance criteria.

Read the corresponding document-specific rules where relevant.

If BuildKnowledge does not yet contain the relevant information, inspect
the source and record verified findings during the work.

## 3. Understand the Existing Implementation

Inspect relevant source files, callers, dependencies, and integration points.

Establish:

- Module and service responsibilities.
- Data ownership and persistence.
- Lifecycle and runtime behavior.
- Public interfaces and message contracts.
- Process and thread boundaries.
- UI integration.
- Initialization, shutdown, and cleanup.
- Shared utilities and libraries.
- Existing tests and what they actually verify.

Trace execution paths. Do not infer behavior from filenames alone.

## 4. Establish a Test Baseline

- Identify relevant existing tests.
- Run feasible tests before implementation.
- Record exact commands and results.
- Identify environment limitations and hardware requirements.
- Do not describe an unexecuted test as passing.

## 5. Define Acceptance and Verification

- Read the task's acceptance criteria.
- If criteria are missing, propose them according to
  `.project/rules/acceptanceCriteria.md`.
- Distinguish explicit requirements from agent-proposed criteria.
- Map applicable criteria to automated tests.
- Define alternative verification for criteria that cannot be automated.

## 6. Independently Verifiable Implementation Phases

When a task has multiple phases, each phase must define:

- Scope and intended behavior.
- Completion and acceptance conditions.
- Executable automated test plan.
- Inputs and expected outputs.
- Relevant failure cases and safety conditions.
- Verification independent of later phases.

Prefer automation.

If automation is not feasible, document the reason, consequences,
alternative verification, and remaining gap.

## 7. Maintain Project Documentation

During implementation:

- Update `.project/inventory.md` using `.scripts/updateInventory.py` when
  source structure or declarations change.
- Update `.project/buildKnowledge.md` with reusable verified findings.
- Update relevant `.docs/` source documentation.
- Maintain acceptance criteria and their test references.
- Record failures and blockers in `.project/failuresAndBlocks.md`.
- Update TODOs or ignored issues only according to the user's decision.
- Keep cross-references current.

## 8. Readiness Gate

Begin implementation only when the following are understood:

- Repository baseline and relevant changes.
- Relevant modules and execution paths.
- Existing behavior and integration contracts.
- Test baseline and environment limitations.
- Task scope and acceptance criteria.
- Verification plans and known risks.

If a prerequisite is blocked, report the blocker rather than silently
proceeding.

## Mandatory Rule

Task-specific instructions may extend these prerequisites but must not
remove, weaken, bypass, or silently reinterpret them.