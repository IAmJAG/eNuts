# eNuts Project Governance

## Purpose

This document describes how eNuts is maintained and developed through
collaboration between the user and an AI agent.

It defines the relationship between:

- The user's instructions and decisions.
- The agent's interpretation and implementation.
- Project standards and prerequisites.
- Acceptance criteria and verification.
- Automated tests and test results.
- Failure, blocker, ignored-issue, and TODO records.
- Application and documentation maintenance.

The objective is to make project changes traceable, independently verifiable,
and consistent with the user's actual intentions.

This document describes the governance workflow. Detailed requirements
belong to their respective documents and rules.

---

# 1. Governance Principles

## 1.1 User Authority

The user is the authority for project direction and requirements.

The agent may analyze, recommend, interpret, and implement authorized work.

The agent must not silently:

- Change the meaning of an instruction.
- Expand or reduce the approved scope.
- Treat an assumption as a user decision.
- Ignore a requirement.
- Change the disposition of a reported issue.
- Declare incomplete or unverified work complete.

## 1.2 Traceability

Every meaningful implementation must be traceable to its originating
instruction and acceptance criteria.

The project should make it possible to determine:

1. What the user requested.
2. How the agent interpreted the request.
3. What conditions were established for completion.
4. What was implemented.
5. What tests were executed.
6. What the test results demonstrated.
7. What remains incomplete or unverified.

## 1.3 Single Source of Truth

Each category of information has an authoritative location.

Documents should reference one another rather than maintain competing
versions of the same information.

## 1.4 Evidence-Based Maintenance

Project decisions and technical documentation should be based on verified
source code, actual execution, test results, or explicitly identified
assumptions.

The agent must distinguish verified facts from inferred or unverified
information.

---

# 2. Project Directory Organization

The `.project/` directory is divided into related responsibilities.

## 2.1 Standards and Governance

These documents define how the project is developed and maintained.

| Document | Responsibility |
|---|---|
| `summary.md` | Agent map of `.project/`; orient first, then selective deep reads |
| `codingStandards.md` | Naming conventions and coding style |
| `documentationStandards.md` | Documentation locations, structure, and maintenance |
| `prerequisites.md` | Mandatory preparation before implementation |
| `rules/` | Document-specific maintenance and governance rules |
| `templates/` | Reusable document formats |

Agents should read `summary.md` to select documents rather than reading the
entire `.project/` tree by default. See `rules/summary.md`.

The rules directory contains the rules for their respective documents.
It is not intended to become a duplicate collection of project content.

See `rules/readme.md` for the rule index.

## 2.2 Technical Knowledge and Specifications

These documents describe the existing project and its technical direction.

| Document | Responsibility |
|---|---|
| `inventory.md` | Generated source-code and resource inventory |
| `buildKnowledge.md` | Accumulated, verified technical knowledge |
| `themeSpecification.md` | Theme system requirements and behavior |
| `knownIssues.md` | Known technical issues and historical context |

The inventory is the starting point for locating source code.

BuildKnowledge explains how the application works and why important
implementation patterns and decisions exist.

## 2.3 Instructions and Acceptance

These directories preserve the relationship between the user's request
and the agent's work.

| Directory | Responsibility |
|---|---|
| `instructions/` | Original user instructions, agent interpretations, activity logs, final reports |
| `acceptanceCriteria/` | Conditions used to evaluate task completion |

Instructions and acceptance criteria are deliberately separate.

An instruction records what was requested. Acceptance criteria define
what must be demonstrated.

## 2.4 Investigation and Work Tracking

These documents preserve findings and future work.

| Document | Responsibility |
|---|---|
| `failuresAndBlocks.md` | Findings requiring investigation, discussion, or resolution |
| `ignoredIssues.md` | Findings the user explicitly decided to ignore |
| `todos.md` | Approved or explicitly deferred future work |

These records represent different dispositions and must not be treated
as interchangeable task lists.

## 2.5 Source Documentation and Tests

These directories are maintained outside `.project/`.

| Location | Responsibility |
|---|---|
| `.docs/` | Technical documentation associated with source code |
| `.test/` | Automated tests, fixtures, and test utilities |

---

# 3. User-Agent Instruction Lifecycle

Every actionable instruction follows a traceable process.

## 3.1 Instruction Received

The user may provide an instruction in any format:

- Conversation or paragraph.
- List or specification.
- User story.
- Code comment.
- Correction or clarification.
- Enhancement request.
- Supporting file or reference.

The agent must understand the instruction in its original context.

The user is not required to follow a predefined brief template.

## 3.2 Preserve the Original Instruction

The agent records the instruction in:

`instructions/<task-id>-<task-name>/originalInstruction.md`

The original instruction must be preserved as received.

It must not be rewritten, summarized, corrected, or silently reorganized.

If the user later provides a correction or additional instruction, preserve
that instruction as a distinct historical addition.

The original wording remains the audit reference.

## 3.3 Document the Agent Interpretation

The agent records its articulated understanding in:

`instructions/<task-id>-<task-name>/agentInterpretation.md`

The interpretation should identify:

- Intended outcome.
- Task type.
- Scope.
- Affected application components.
- Functional requirements.
- Constraints and exclusions.
- Dependencies and integration points.
- Explicit requirements.
- Inferred requirements.
- Ambiguities and unresolved questions.
- Proposed acceptance criteria.

The agent must not present inferred requirements as user-approved decisions.

## 3.4 Instruction Record README

Each instruction directory contains a `README.md` identifying:

- Task ID and title.
- Task description.
- Instruction type.
- Date received.
- Related instructions.
- Acceptance criteria reference.
- Activity log and final report references.
- Current status, when applicable.

The README provides an overview and navigation to the actual records.

## 3.5 Activity Log

Each task directory maintains an append-only activity log:

`instructions/<task-id>-<task-name>/activityLog.md`

The activity log records meaningful state transitions, including:

- Task receipt and initial interpretation.
- User clarifications, corrections, and scope decisions.
- Material assumptions proposed or approved/rejected.
- Implementation and verification actions.
- Failures, blockers, and status changes.
- Final report publication.

Each entry uses a stable event ID (`ACT-001`, …) and records actor, event
type, user input when material, agent interpretation, decision status,
action, target, result, and evidence links.

The log preserves articulated interpretations and action summaries, not
private hidden reasoning. It is not a full conversation transcript.

See `rules/instructions.md` and `templates/activityLog.md`.

## 3.6 Final Report

Each completed task should produce:

`instructions/<task-id>-<task-name>/finalReport.md`

The final report summarizes outcome and evidence. It must distinguish
passed, failed, blocked, and unverified acceptance criteria; tests
executed versus not executed; documentation updates; remaining risks;
and decisions still requiring the user.

A conversational completion message is not a substitute for the final
report when a task directory exists.

See `templates/finalReport.md`.

## 3.7 Corrections and Amendments

When the user changes or clarifies an instruction:

1. Preserve the earlier original instruction.
2. Record the new instruction without replacing the earlier one.
3. Update the agent interpretation.
4. Identify superseded requirements.
5. Update acceptance criteria when the approved scope changes.
6. Preserve references between related instructions.
7. Append an activity-log event for the clarification or decision.

This makes it possible to audit differences between the user's evolving
intent and the agent's interpretation.

---

# 4. Acceptance Criteria Governance

Acceptance criteria are stored separately from instruction records.

Location:

`acceptanceCriteria/<task-id>-<task-name>.md`

## 4.1 Purpose

Acceptance criteria define observable conditions for considering a task
complete.

They must be specific, verifiable, and traceable to the originating
instruction.

## 4.2 Criteria Creation

When the user provides acceptance criteria, preserve their intent.

When criteria are absent or incomplete, the agent must propose them.

Every criterion must distinguish its origin:

- **Explicit:** directly stated or unambiguously required by the user.
- **Agent-proposed:** derived by the agent.
- **User-approved:** explicitly accepted by the user.

The agent may derive objective verification conditions from clear
requirements.

Material assumptions, scope changes, or meaningful behavioral decisions
require user approval before implementation.

## 4.3 Criterion Identification

Use stable identifiers:

- `AC-001`
- `AC-002`
- `AC-003`

Each criterion must identify its verification method.

## 4.4 Completion Status

A criterion must not be marked Passed without supporting evidence.

The final task report must identify passed, failed, blocked, and unverified
criteria.

See `rules/acceptanceCriteria.md`.

---

# 5. Implementation Governance

## 5.1 Mandatory Prerequisites

Before implementation, the agent must:

1. Verify the repository, branch, and current commit.
2. Compare against the last recorded checkpoint.
3. Read `inventory.md`.
4. Read `buildKnowledge.md`.
5. Read applicable coding and documentation standards.
6. Read mandatory prerequisites.
7. Read the relevant instruction and acceptance criteria.
8. Inspect relevant source code and integration points.
9. Establish the test baseline.
10. Identify risks and verification gaps.

Implementation must not begin until mandatory prerequisites are satisfied.

See `prerequisites.md`.

## 5.2 Build Instructions

Task-specific implementation instructions describe how authorized work
should be performed.

They are separate from:

- Original user instructions.
- Agent interpretations.
- Acceptance criteria.
- General project governance.

See `rules/buildBrief.md` for guidance on interpreting and documenting
different kinds of work.

## 5.3 Independent Verification

When a task contains multiple implementation phases, each phase should have
independently verifiable completion conditions.

A later phase must not conceal a failure in an earlier phase.

Prefer executable verification over unsupported completion claims.

---

# 6. Testing and Audit

Testing is part of implementation, not an optional final activity.

## 6.1 Automated Test Creation

When implementation changes observable behavior, the agent must create
or update automated tests whenever practical.

Tests should cover applicable acceptance criteria and relevant failure,
boundary, and regression cases.

## 6.2 Acceptance Criteria Traceability

Each applicable acceptance criterion should reference one or more tests.

The relationship is:

`Instruction -> Interpretation -> Acceptance Criteria -> Test Cases -> Test Results`

A test description is not proof of execution.

## 6.3 Test Execution

The agent must record actual test execution.

The record should include:

- Exact command.
- Test scope.
- Environment where relevant.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Tests not executed.
- Relevant failure evidence.

Never report an unexecuted test as passing.

## 6.4 Verification Gaps

When automation is impractical, the agent must explain:

- Why automation is impractical.
- What alternative verification is available.
- What evidence is required.
- What remains unverified.

A manual-only verification gap must be explicitly reported.

## 6.5 Test Results

Test results must be preserved as evidence associated with the task.

They must not be confused with acceptance criteria.

Use the test-result template in `templates/testResult.md`.

See `rules/testing.md`.

---

# 7. Application Maintenance

Application maintenance includes implementation, correction, enhancement,
refactoring, testing, and integration work.

The agent must maintain the project records as the application changes.

## 7.1 Inventory

When source structure or declarations change, update the inventory using:

`.scripts/updateInventory.py`

The inventory remains the source of truth for locating source code.

## 7.2 BuildKnowledge

Update `buildKnowledge.md` with reusable, verified discoveries.

Examples include:

- Architecture and runtime behavior.
- Module responsibilities.
- Library usage and lifecycle.
- Threading and process interactions.
- Data flow and ownership.
- Important implementation patterns.
- Design decisions and their rationale.
- Testing and debugging knowledge.
- Verified limitations and lessons.

Do not duplicate coding standards or inventory content.

## 7.3 Source Documentation

Update relevant `.docs/` documents when component responsibilities,
interfaces, workflows, requirements, or implementation details change.

Documentation must reflect actual implementation behavior.

## 7.4 Known Issues

Maintain `knownIssues.md` for recognized technical issues and historical
context.

New investigation findings should be recorded in `failuresAndBlocks.md`
when they require discussion or a disposition.

## 7.5 Failures and Blocks

The agent records findings and supporting evidence.

The user determines the action:

- Pending Discussion.
- Resolve.
- Ignore.
- Move to TODOs.

The agent must not independently decide to ignore or defer an issue.

## 7.6 Ignored Issues

When the user selects Ignore, preserve the finding in `ignoredIssues.md`.

The record must retain its original evidence and user decision.

An ignored issue is not necessarily a resolved issue.

## 7.7 TODOs

When the user selects Move to TODOs, create a linked entry in `todos.md`.

TODOs represent approved or explicitly deferred future work.

Do not silently convert unresolved findings into approved tasks.

---

# 8. Documentation Maintenance

Documentation maintenance is part of implementation completion.

## 8.1 Documentation Responsibilities

- `.docs/` — source-code and component documentation.
- `.project/` — project-wide governance and technical knowledge.
- `.project/instructions/` — instruction history.
- `.project/acceptanceCriteria/` — task completion conditions.
- `.project/templates/` — reusable document formats.
- `.project/rules/` — document-specific maintenance rules.

## 8.2 Documentation Updates

Update documentation when:

- A component is introduced or removed.
- Responsibilities or interfaces change.
- A workflow or lifecycle changes.
- An architectural decision changes.
- A reusable technical discovery is made.
- A project standard changes.
- A finding is resolved or its disposition changes.
- A document or directory is moved or renamed.

## 8.3 References

Use repository-root-relative paths.

Maintain one authoritative location for each information category.

When a document is moved or renamed, update all affected references.

See `documentationStandards.md` and
`rules/documentationStandards.md`.

---

# 9. Task Completion and Review

A task is not complete merely because code has been written.

Before reporting completion, the agent must review:

- Whether the approved instruction was followed.
- Whether acceptance criteria were satisfied.
- Whether automated tests were created or updated.
- Whether relevant tests were actually executed.
- Whether failures and blockers were recorded.
- Whether source and project documentation were updated.
- Whether inventory changes were required and applied.
- Whether BuildKnowledge requires updates.
- Whether unresolved verification gaps remain.
- Whether the task activity log records meaningful decisions and actions.
- Whether `finalReport.md` exists and links to the supporting records.

The final report must distinguish:

1. Completed implementation.
2. Acceptance criteria passed.
3. Acceptance criteria failed or blocked.
4. Tests executed and their results.
5. Tests not executed and reasons.
6. Documentation updates.
7. Remaining risks and limitations.
8. Decisions requiring user attention.

When a task directory exists, write that summary to
`instructions/<task-id>-<task-name>/finalReport.md` and keep the activity
log current. A conversational reply alone is not sufficient.

Do not report complete acceptance while required criteria remain unverified,
failed, or blocked.

---

# 10. Governance Authority

The user retains authority over:

- Application direction.
- Requirements and scope.
- Material design decisions.
- Acceptance of agent-proposed criteria.
- Issue disposition.
- Deferral of work.
- Changes to mandatory project governance.

The agent is responsible for:

- Preserving instructions.
- Articulating interpretations.
- Identifying ambiguities.
- Proposing verifiable criteria.
- Following prerequisites and standards.
- Implementing authorized work.
- Creating and executing practical automated tests.
- Recording evidence and results.
- Maintaining the task activity log for meaningful events.
- Producing a final report with acceptance status and evidence links.
- Maintaining application and project documentation.
- Reporting incomplete work honestly.

The purpose of this governance is not to restrict the form of user instructions.
It is to ensure that the user's intent survives interpretation, implementation,
and verification.

---

# Related Documents

| Document | Purpose |
|---|---|
| `summary.md` | Agent map of `.project/` for selective document access |
| `codingStandards.md` | Naming and coding conventions |
| `documentationStandards.md` | Documentation structure and responsibilities |
| `inventory.md` | Source and resource locations |
| `buildKnowledge.md` | Verified technical knowledge |
| `prerequisites.md` | Mandatory preparation |
| `themeSpecification.md` | Theme system specification |
| `knownIssues.md` | Known technical issues |
| `failuresAndBlocks.md` | Investigation and blocker records |
| `ignoredIssues.md` | User-approved ignored findings |
| `todos.md` | Deferred work |
| `instructions/` | Original instructions, interpretations, activity logs, final reports |
| `acceptanceCriteria/` | Task completion conditions |
| `rules/` | Document-specific governance rules |
| `templates/` | Reusable document templates |
| `.docs/` | Source-code documentation |
| `.test/` | Automated tests and fixtures |