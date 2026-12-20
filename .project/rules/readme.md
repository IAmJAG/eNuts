# eNuts Project Governance

## Purpose

This document describes how eNuts is maintained and developed through
collaboration between the user and an AI agent.

It defines the relationship between:

- User instructions and decisions.
- Agent interpretation and implementation.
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
- Expand or reduce approved scope.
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

The `.project/` directory contains project-wide governance, technical
knowledge, instructions, specifications, investigation records, and
maintenance documentation.

## 2.1 Standards and Governance

| Document or Directory | Responsibility |
|---|---|
| `readme.md` | Project governance and agent collaboration workflow |
| `codingStandards.md` | Naming conventions and coding style |
| `documentationStandards.md` | Documentation responsibilities and maintenance |
| `prerequisites.md` | Mandatory preparation before implementation |
| `rules/` | Rules governing individual project documents and workflows |
| `templates/` | Individual reusable document templates |

See `rules/readme.md` for the rule index.

## 2.2 Technical Knowledge and Specifications

| Document | Responsibility |
|---|---|
| `inventory.md` | Generated source-code and resource inventory |
| `buildKnowledge.md` | Accumulated, verified technical knowledge |
| `themeSpecification.md` | Theme system requirements and behavior |
| `knownIssue.md` | Known technical issues and historical context |

The inventory is the starting point for locating source code.

BuildKnowledge explains how the application works and why important
implementation patterns and decisions exist.

## 2.3 Instructions and Acceptance

| Directory | Responsibility |
|---|---|
| `instructions/` | Original user instructions and agent interpretations |
| `acceptanceCriteria/` | Conditions used to evaluate task completion |

Instructions and acceptance criteria are deliberately separate.

An instruction records what was requested. Acceptance criteria define
what must be demonstrated.

Each instruction session should preserve:

- `README.md`
- `originalInstruction.md`
- `agentInterpretation.md`

The original instruction must remain unchanged.

## 2.4 Investigation and Work Tracking

| Document | Responsibility |
|---|---|
| `failuresAndBlocks.md` | Findings requiring investigation, discussion, or a disposition |
| `ignoredIssues.md` | Findings the user explicitly decided to ignore |
| `todos.md` | Approved or explicitly deferred future work |

These records represent different dispositions and must not be treated
as interchangeable task lists.

### Failures and Blocks

The agent records findings and supporting evidence.

The user determines the action:

- Pending Discussion.
- Resolve.
- Ignore.
- Move to TODOs.

The agent must not independently decide to ignore or defer an issue.

### Ignored Issues

When the user selects Ignore, preserve the finding in `ignoredIssues.md`.

The ignored-issues register must contain:

- A stable ignored-issue identifier.
- The original finding and description.
- The user's decision and reason, when provided.
- Known consequences and accepted risks.
- References to the original issue or investigation report.
- References to related recommendation documents.
- Conditions that would justify reconsideration.

An ignored issue is not necessarily a resolved issue.

Do not delete or replace the original report. The ignored-issues register
provides traceability to the original finding and its disposition.

See `rules/ignoredIssues.md`.

### TODOs

When the user selects Move to TODOs, create a linked entry in `todos.md`.

TODOs represent approved or explicitly deferred future work.

Do not silently convert unresolved findings into approved tasks.

---

# 3. Source Documentation and Tests

These directories are maintained outside `.project/`.

| Location | Responsibility |
|---|---|
| `.docs/` | Source-code, module, component, and implementation documentation |
| `.test/` | Automated tests, fixtures, and test utilities |

The `.docs/` hierarchy follows the source-code organization where appropriate.

Project governance, task instruction history, acceptance criteria, and
general project-wide technical knowledge belong in `.project/`, not `.docs/`.

---

# 4. User-Agent Instruction Lifecycle

Every actionable instruction follows a traceable process.

## 4.1 Instruction Received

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

## 4.2 Preserve the Original Instruction

The agent records the instruction in:

`instructions/<agentSessionName>/originalInstruction.md`

The original instruction must be preserved as received.

It must not be rewritten, summarized, corrected, or silently reorganized.

If the user later provides a correction or additional instruction, preserve
that instruction as a distinct historical addition.

The original wording remains the audit reference.

## 4.3 Document the Agent Interpretation

The agent records its articulated understanding in:

`instructions/<agentSessionName>/agentInterpretation.md`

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

## 4.4 Instruction Record README

Each instruction directory contains a `README.md` identifying:

- Agent session name.
- Task description.
- Instruction type.
- Date received.
- Related instructions.
- Acceptance criteria reference.
- Current status, when applicable.

The README provides an overview and navigation to the actual records.

## 4.5 Corrections and Amendments

When the user changes or clarifies an instruction:

1. Preserve the earlier original instruction.
2. Record the new instruction without replacing the earlier one.
3. Update the agent interpretation.
4. Identify superseded requirements.
5. Update acceptance criteria when the approved scope changes.
6. Preserve references between related instructions.

This makes it possible to audit differences between the user's evolving
intent and the agent's interpretation.

---

# 5. Acceptance Criteria Governance

Acceptance criteria are stored separately from instruction records.

Location:

`acceptanceCriteria/<agentSessionName>.md`

## 5.1 Purpose

Acceptance criteria define observable conditions for considering a task
complete.

They must be specific, verifiable, and traceable to the originating
instruction.

## 5.2 Criteria Creation

When the user provides acceptance criteria, preserve their intent.

When criteria are absent or incomplete, the agent must propose them.

Every criterion must distinguish its origin:

- **Explicit:** Directly stated or unambiguously required by the user.
- **Agent-proposed:** Derived by the agent.
- **User-approved:** Explicitly accepted by the user.

The agent may derive objective verification conditions from clear
requirements.

Material assumptions, scope changes, or meaningful behavioral decisions
require user approval before implementation.

## 5.3 Criterion Identification

Use stable identifiers:

- `AC-001`
- `AC-002`
- `AC-003`

Each criterion must identify its verification method.

## 5.4 Completion Status

A criterion must not be marked Passed without supporting evidence.

The final task report must identify passed, failed, blocked, and unverified
criteria.

See `rules/acceptanceCriteria.md`.

---

# 6. Implementation Governance

## 6.1 Mandatory Prerequisites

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

## 6.2 Build Instructions

Task-specific implementation instructions describe how authorized work
should be performed.

They are separate from:

- Original user instructions.
- Agent interpretations.
- Acceptance criteria.
- General project governance.

See `rules/buildBrief.md` for guidance on interpreting and documenting
different kinds of work.

## 6.3 Independent Verification

When a task contains multiple implementation phases, each phase should have
independently verifiable completion conditions.

A later phase must not conceal a failure in an earlier phase.

Prefer executable verification over unsupported completion claims.

---

# 7. Testing and Audit

Testing is part of implementation, not an optional final activity.

## 7.1 Automated Test Creation

When implementation changes observable behavior, the agent must create
or update automated tests whenever practical.

Tests should cover applicable acceptance criteria and relevant failure,
boundary, and regression cases.

## 7.2 Acceptance Criteria Traceability

Each applicable acceptance criterion should reference one or more tests.

The relationship is:

`Instruction -> Interpretation -> Acceptance Criteria -> Test Cases -> Test Results`

A test description is not proof of execution.

## 7.3 Test Execution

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

## 7.4 Verification Gaps

When automation is impractical, the agent must explain:

- Why automation is impractical.
- What alternative verification is available.
- What evidence is required.
- What remains unverified.

A manual-only verification gap must be explicitly reported.

## 7.5 Test Results

Test results must be preserved as evidence associated with the task.

They must not be confused with acceptance criteria.

Use the test-result template in `.project/templates/`.

See `rules/testing.md`.

---

# 8. Application Maintenance

Application maintenance includes implementation, correction, enhancement,
refactoring, testing, and integration work.

The agent must maintain the project records as the application changes.

## 8.1 Inventory

When source structure or declarations change, update the inventory using:

`.scripts/updateInventory.py`

The inventory remains the source of truth for locating source code.

## 8.2 BuildKnowledge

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

## 8.3 Source Documentation

Update relevant `.docs/` documents when component responsibilities,
interfaces, workflows, requirements, or implementation details change.

Documentation must reflect actual implementation behavior.

## 8.4 Known Issues

Maintain `knownIssue.md` for recognized technical issues and historical
context.

New investigation findings should be recorded in `failuresAndBlocks.md`
when they require discussion or a disposition.

## 8.5 Failures and Blocks

The agent records findings and supporting evidence.

The user determines the action:

- Pending Discussion.
- Resolve.
- Ignore.
- Move to TODOs.

The agent must not independently decide to ignore or defer an issue.

## 8.6 Ignored Issues

When the user selects Ignore, preserve the finding in `ignoredIssues.md`.

Maintain references to the original issue report and any related
recommendations.

Preserve the original evidence and user decision.

An ignored issue is not necessarily a resolved issue.

## 8.7 TODOs

When the user selects Move to TODOs, create a linked entry in `todos.md`.

TODOs represent approved or explicitly deferred future work.

Do not silently convert unresolved findings into approved tasks.

---

# 9. Documentation Maintenance

Documentation maintenance is part of implementation completion.

## 9.1 Documentation Responsibilities

- `.docs/` — source-code and component documentation.
- `.project/` — project-wide governance and technical knowledge.
- `.project/instructions/` — instruction history.
- `.project/acceptanceCriteria/` — task completion conditions.
- `.project/templates/` — individual reusable document templates.
- `.project/rules/` — document-specific maintenance rules.

## 9.2 Templates

Templates are reusable starting points, not mandatory document layouts.

Each template must be maintained as an individual file under
`.project/templates/`.

Examples include:

- Source-code documentation.
- Requirements.
- Implementation details.
- Acceptance criteria.
- Test specifications.
- Test results.
- Failure reports.
- Blocker reports.
- TODO records.
- Ignored-issue records.
- Instruction records.

The template governance rule is maintained separately in
`.project/rules/templates.md`.

Use templates appropriate to the actual task. Do not add irrelevant
sections merely to satisfy a template.

## 9.3 Documentation Updates

Update documentation when:

- A component is introduced or removed.
- Responsibilities or interfaces change.
- A workflow or lifecycle changes.
- An architectural decision changes.
- A reusable technical discovery is made.
- A project standard changes.
- A finding is resolved or its disposition changes.
- A document or directory is moved or renamed.

## 9.4 References

Use repository-root-relative paths.

Maintain one authoritative location for each information category.

When a document is moved or renamed, update all affected references.

See `documentationStandards.md` and
`rules/documentationStandards.md`.

---

# 10. Task Completion and Review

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

The final report must distinguish:

1. Completed implementation.
2. Acceptance criteria passed.
3. Acceptance criteria failed or blocked.
4. Tests executed and their results.
5. Tests not executed and reasons.
6. Documentation updates.
7. Remaining risks and limitations.
8. Decisions requiring user attention.

Do not report complete acceptance while required criteria remain unverified,
failed, or blocked.

---

# 11. Governance Authority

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
- Maintaining application and project documentation.
- Reporting incomplete work honestly.

The purpose of this governance is not to restrict the form of user instructions.
It is to ensure that the user's intent survives interpretation, implementation,
and verification.

---

# Related Documents

| Document | Purpose |
|---|---|
| `inventory.md` | Source and resource locations |
| `buildKnowledge.md` | Verified technical knowledge |
| `codingStandards.md` | Naming and coding conventions |
| `documentationStandards.md` | Documentation structure and responsibilities |
| `prerequisites.md` | Mandatory preparation |
| `themeSpecification.md` | Theme system specification |
| `knownIssue.md` | Known technical issues |
| `failuresAndBlocks.md` | Investigation and blocker records |
| `ignoredIssues.md` | User-approved ignored findings |
| `todos.md` | Approved or deferred work |
| `rules/readme.md` | Index of project rules |