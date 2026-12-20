# Implementation Prerequisites

**Do not begin implementation until all applicable mandatory prerequisites are completed.**

These prerequisites establish the minimum preparation required to make
implementation informed, traceable, and independently verifiable.

Task-specific prerequisites may extend these requirements but must not
remove, weaken, or bypass them.

## 1. Establish the Baseline

Before beginning work:

- Confirm the repository, target branch, and current commit.
- Compare the current commit against the last recorded checkpoint when available.
- Review relevant intervening changes.
- Preserve existing user work.
- Do not fabricate a commit or baseline.
- If the baseline cannot be inspected, state the limitation.

## 2. Read Mandatory Documentation

Before searching source code:

0. Read `.project/summary.md` to orient to `.project/` and select which
   governance documents apply. Do not read the entire `.project/` tree by
   default; open only what the task requires after orientation.

Then read:

1. `.project/inventory.md`
2. `.project/buildKnowledge.md`
3. `.project/codingStandards.md`
4. `.project/documentationStandards.md`
5. `.project/prerequisites.md`
6. The applicable task instruction and acceptance criteria.

Read the corresponding document-specific rules where relevant.

If BuildKnowledge does not yet contain the relevant information, inspect
the source and record verified findings during the work.

For investigation-only tasks, read the documentation relevant to the
questions being investigated. Explain any document that is not applicable
to the investigation.

## 2.1 Canonical Project Paths for Briefs and Instructions

Briefs, task instructions, and agent references must use these
authoritative repository paths. Do not cite obsolete locations such as
`.docs/rules/`, `.kilocode/`, or former separate naming/coding-style
documents.

| Path | Role |
|---|---|
| `.project/summary.md` | Agent map of `.project/` (orient first; selective deep reads) |
| `.project/inventory.md` | Generated source and asset inventory |
| `.project/buildKnowledge.md` | Accumulated technical knowledge |
| `.project/codingStandards.md` | Naming conventions and coding style |
| `.project/documentationStandards.md` | Documentation responsibilities |
| `.project/prerequisites.md` | Mandatory preparation before implementation |
| `.project/failuresAndBlocks.md` | Findings requiring disposition |
| `.project/knownIssues.md` | Recognized technical issues |
| `.project/ignoredIssues.md` | User-approved ignored findings |
| `.project/todos.md` | Approved or deferred future work |
| `.project/readme.md` | Project governance overview |
| `.project/rules/` | Document-specific governance rules |
| `.project/templates/` | Reusable document templates |
| `.docs/` | Source-code documentation |
| `.scripts/updateInventory.py` | Inventory generator |

Governing rules for each maintained document live under `.project/rules/`
with matching filenames (for example `.project/rules/knownIssues.md`).

## 3. Understand the Existing Implementation

For work involving existing application behavior or source code, inspect
the relevant source files, callers, dependencies, and integration points.

Establish the applicable details:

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

For documentation-only or investigation-only work, inspect the source
material necessary to establish the accuracy of the requested result.
Do not require unrelated implementation analysis.

## 4. Establish a Test Baseline

For implementation or test-related work:

- Identify relevant existing tests.
- Run feasible tests before implementation.
- Record exact commands and results.
- Identify environment limitations and hardware requirements.
- Do not describe an unexecuted test as passing.

For documentation-only work, determine whether automated documentation,
link, formatting, or consistency checks are applicable.

For investigation-only work, run tests only when they provide evidence
needed to answer the investigation questions.

If testing is not applicable, state why.

## 5. Define Acceptance and Verification

Before implementation:

- Read the task's acceptance criteria.
- If criteria are missing, propose them according to
  `.project/rules/acceptanceCriteria.md`.
- Distinguish explicit requirements from agent-proposed criteria.
- Map applicable criteria to automated tests.
- Define alternative verification for criteria that cannot be automated.

For investigation-only work, define the questions to be answered and
the evidence required to support the findings.

For documentation-only work, define the documents, references, and
consistency conditions that must be verified.

Do not treat an investigation conclusion or documentation update as
authorization for unrelated implementation.

## 6. Independently Verifiable Implementation Phases

When a task has multiple implementation phases, each phase must define:

- Scope and intended behavior.
- Completion and acceptance conditions.
- Executable automated test plan.
- Inputs and expected outputs.
- Relevant failure cases and safety conditions.
- Verification independent of later phases.

Prefer automation.

If automation is not feasible, document the reason, consequences,
alternative verification, and remaining gap.

For tasks that do not involve implementation phases, define an appropriate
independent verification approach instead.

## 7. Maintain Project Documentation

During implementation or other work that changes project knowledge:

- Update `.project/inventory.md` using `.scripts/updateInventory.py` when
  source structure or declarations change.
- Update `.project/buildKnowledge.md` with reusable verified findings.
- Update relevant `.docs/` source documentation.
- Maintain acceptance criteria and their test references.
- Record failures and blockers in `.project/failuresAndBlocks.md`.
- Update TODOs or ignored issues only according to the user's decision.
- Keep cross-references current.

For documentation-only work, update the affected authoritative documents
and their references.

For investigation-only work, record findings in the appropriate project
document when the task or user requires persistent documentation.

Do not create unrelated documentation changes merely to satisfy a
requirement that does not apply to the task.

## 8. Readiness Gate

### 8.1 Implementation Tasks

Begin implementation only when the following are understood:

- Repository baseline and relevant changes.
- Relevant modules and execution paths.
- Existing behavior and integration contracts.
- Test baseline and environment limitations.
- Task scope and acceptance criteria.
- Verification plans and known risks.

### 8.2 Investigation-Only Tasks

Begin the investigation when the following are understood:

- Repository baseline.
- Relevant documentation and source material.
- Questions to be answered.
- Evidence needed to support conclusions.
- Investigation scope and exclusions.

An investigation-only task does not require implementation readiness.
It must not modify application behavior unless the user separately
authorizes implementation.

### 8.3 Documentation-Only Tasks

Begin documentation changes when the following are understood:

- Repository baseline.
- Authoritative document locations.
- Applicable documentation standards and rules.
- Source material needed to verify accuracy.
- Required references and consistency checks.

A documentation-only task does not require an unrelated application
implementation test baseline.

### 8.4 Applicability and Exceptions

Prerequisites must be applied according to the actual task scope.

When a prerequisite does not apply:

- Identify the prerequisite.
- Explain why it is not applicable.
- Identify the alternative verification, if any.
- Do not silently omit it.

When a prerequisite is blocked:

- Identify the blocker.
- Explain its effect on the task.
- State whether work can safely continue.
- Do not silently bypass the requirement.

## Mandatory Rule

Task-specific instructions may extend these prerequisites but must not
remove, weaken, bypass, or silently reinterpret them.

If the task changes from investigation or documentation into implementation,
the implementation prerequisites and readiness gate apply before that
implementation begins.