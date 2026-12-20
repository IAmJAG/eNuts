# Prerequisites — Mandatory for Every eNuts Implementation BRIEF

**Do not begin implementation until all prerequisites are completed.**

Task-specific prerequisites may be added, but these requirements must not be removed or weakened.

## 1. Establish the baseline

- Confirm repository, target branch, and current commit from the available project context.
- Compare against the last recorded checkpoint when available and review relevant intervening changes.
- Preserve existing user work; do not overwrite or revert unrelated changes.
- If a baseline cannot be inspected, state the limitation and what remains unverified.
- Never fabricate a commit or baseline.

## 2. Read mandatory documentation before source search
1. `.project/inventory.md`
2. `.project/buildKnowledge.md`
3. `.project/namingConventions.md`
4. `.project/codingStyle.md`
5. `.project/documentation.md`

If `buildKnowledge.md` does not exist, read the rules at `.project/buildKnowledge.md` and create it during the build and populate it with verified findings.

## 3. Understand the existing implementation
Inspect relevant source, callers, dependencies, and integration points.

Establish:
- module and service responsibilities;
- data ownership and persistence;
- lifecycle and runtime behavior;
- public interfaces and message contracts;
- process boundaries;
- UI integration;
- initialization, shutdown, and threading behavior;
- shared utilities and libraries;
- existing tests and what they actually verify.

Trace execution paths. Do not infer behavior from filenames alone.

## 4. Establish a test baseline
- Identify and run feasible relevant tests before implementation.
- Record exact commands and results.
- Identify environment limitations, unavailable dependencies, and hardware requirements.
- Never describe an unexecuted test as passing.

## 5. Independently verifiable phases
Every phase must define:
- scope and intended behavior;
- completion and acceptance criteria;
- executable automated test plan;
- inputs and expected outputs;
- relevant failure cases and safety conditions;
- verification independent of later phases.

Prefer automation. Manual UI interaction must not be the sole evidence when automation is practical.

If automation is not feasible, prominently mark **BLOCKER**, **HIGH RISK**, or **VERIFICATION GAP**.
Explain why automation is not feasible, the consequences, alternative verification, and exactly what remains unverified.

## 6. Maintain documentation

- Update run `.scripts/updateInventory.py` to update the `.project/inventory.md`
- Update `.project/buildKnowledge.md` throughout implementation.
- Maintain and follow reponses from `.project/failuresAndBloks.md`.
- Keep all document references aligned with `.docs/rules/`.

## 7. Readiness gate

Begin implementation only when the following are understood:

- verified repository baseline and relevant intervening changes;
- relevant modules and execution paths;
- existing behavior and integration contracts;
- test baseline and environment limitations;
- phase boundaries and acceptance criteria;
- verification plans and known risks.

If a prerequisite is blocked, report the blocker rather than silently proceeding.

## Mandatory rule

Task-specific prerequisites may extend this standard but must not remove, weaken, bypass, or silently reinterpret any requirement in this document.