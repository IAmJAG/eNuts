# eNuts Build Knowledge

## Purpose

This document contains accumulated, reusable technical knowledge about
the eNuts application.

It explains how the implementation works, how its components interact,
how its libraries are used, and why important technical decisions and
implementation patterns exist.

It is intended to prevent future implementation work from relying on
assumptions, rediscovering established behavior, or repeating previously
encountered mistakes.

**Mandatory:** Read this document before beginning implementation work.

See `.project/rules/buildKnowledge.md` for its maintenance requirements.

---

# 1. Relationship with Other Project Documents

BuildKnowledge has a distinct responsibility from the other project
documents.

| Document | Responsibility |
|---|---|
| `.project/inventory.md` | Generated source-code and resource inventory |
| `.project/buildKnowledge.md` | Accumulated technical and architectural knowledge |
| `.project/codingStandards.md` | Naming conventions and coding style |
| `.project/documentationStandards.md` | Documentation responsibilities and standards |
| `.project/prerequisites.md` | Mandatory preparation before implementation |
| `.docs/` | Source-code and component documentation |
| `.project/knownIssue.md` | Known technical issues and historical context |

The inventory identifies where code is located.

BuildKnowledge explains how that code works and how its parts interact.

BuildKnowledge must not duplicate the complete inventory, coding
standards, or source-code documentation.

---

# 2. Architecture and Runtime

Document verified information about the application's architecture
and runtime behavior.

Topics may include:

- Application architecture and subsystem boundaries.
- Application startup and initialization.
- Application shutdown and cleanup.
- Runtime execution flow.
- Threading and asynchronous execution.
- Process boundaries.
- Inter-process communication.
- Data flow and control flow.
- State ownership and lifecycle responsibilities.
- Resource management.

For each significant subsystem, explain its responsibility and its
relationship with other subsystems.

---

# 3. Libraries and Frameworks

Document how external libraries and frameworks are actually used
within eNuts.

For each relevant dependency, record:

- Library or framework name.
- Its responsibility in the application.
- Where it is used.
- How it is initialized and configured.
- Its lifecycle requirements.
- Important integration details.
- Constraints and compatibility considerations.
- Relevant tests.
- Known failure modes or limitations.

Do not merely reproduce the dependency list.

The objective is to preserve the practical knowledge necessary to use
each dependency correctly within this application.

---

# 4. Module Responsibilities and Interactions

Document significant modules, services, and subsystems.

For each relevant component, record:

- Its responsibility.
- Its public interfaces and contracts.
- Its dependencies.
- How it communicates with other components.
- Important messages, events, and data structures.
- Ownership of state and resources.
- Lifecycle responsibilities.
- Architectural boundaries that must be preserved.

Use source paths from `.project/inventory.md` when identifying
implementation locations.

---

# 5. Established Implementation Patterns

Record reusable patterns established within the application.

Examples include:

- UI construction and event handling.
- Service implementation and dependency management.
- Messaging and communication.
- Persistence and storage.
- Configuration management.
- Error handling and logging.
- Threading and process coordination.
- Testing and validation.

Explain when a pattern is appropriate and why it is used.

Do not duplicate the naming and coding requirements in
`.project/codingStandards.md`.

---

# 6. Architecture Decisions and Rationale

Preserve important technical decisions and their reasoning.

For each significant decision, document:

- **Problem:** The requirement or constraint being addressed.
- **Decision:** The selected technical approach.
- **Alternatives:** Other approaches considered, when known.
- **Rationale:** Why the selected approach was chosen.
- **Consequences:** Benefits, limitations, and trade-offs.
- **References:** Related implementation locations and documentation.

Distinguish decisions explicitly made by the user from technical
recommendations and decisions approved during implementation.

Do not present an inferred explanation as an explicitly approved decision.

---

# 7. Testing and Debugging Knowledge

Record reusable information about testing and troubleshooting.

Topics may include:

- Test execution commands.
- Test environment requirements.
- Reusable fixtures and helpers.
- Synthetic data generation.
- Integration testing strategies.
- Important boundary and failure cases.
- Diagnostic procedures.
- Common sources of regressions.
- Limitations of automated verification.

Do not claim a test was executed unless it was actually run.

Test results associated with a particular task should remain in the
appropriate task or test-result record.

---

# 8. Technical Limitations and Lessons

Preserve verified technical lessons that can influence future work.

Examples include:

- Fragile integration points.
- Platform-specific behavior.
- Resource and lifecycle constraints.
- Compatibility limitations.
- Known edge cases.
- Unresolved technical debt.
- Previous implementation approaches that caused problems.
- Lessons learned from debugging and testing.

Do not silently convert an unverified suspicion into an established
technical limitation.

Task-specific failures and their dispositions belong in the
appropriate issue-tracking documents.

---

# 9. Evidence and Verification

Every technical entry must be grounded in at least one of the following:

- Direct source-code inspection.
- Actual execution.
- Executed automated tests.
- Authoritative project documentation.
- An explicitly recorded and approved technical decision.

Use the following classifications when necessary:

| Classification | Meaning |
|---|---|
| Verified | Confirmed by source inspection, execution, tests, or authoritative documentation |
| Inferred | A reasoned interpretation that has not yet been confirmed |
| Unverified | Requires further investigation |
| Obsolete | Previously applicable information that no longer describes current behavior |

When existing implementation contradicts an entry, investigate and
correct the document.

Do not preserve incorrect information merely because it was previously
documented.

---

# 10. Maintenance During Implementation

BuildKnowledge must be maintained throughout implementation, not merely
at the end of a task.

For every relevant build, enhancement, correction, or refactoring:

1. Read the relevant existing knowledge before implementation.
2. Verify relevant information against the current implementation.
3. Record newly discovered reusable technical knowledge.
4. Correct outdated or contradicted information.
5. Document important constraints and decisions.
6. Update the document before completing the task.

Not every implementation task will produce new BuildKnowledge.

When no reusable technical knowledge is discovered, do not add
unnecessary content simply to create an update.

---

# 11. Organization and Maintenance Rules

Organize entries by architectural subject and subsystem.

Prefer updating an existing section over creating duplicate entries.

Use repository-root-relative paths when referencing project files.

Keep references current when source files or documentation are moved
or renamed.

Separate reusable technical knowledge from:

- Task-specific instructions.
- Acceptance criteria.
- Temporary implementation notes.
- Individual test execution results.
- Issue dispositions.
- Coding standards.
- Source-code documentation.

Refer to the authoritative document instead of reproducing its contents.

---

# 12. Initial Documentation Status

This document is intended to be populated progressively through
verified source inspection, testing, and implementation.

Do not fabricate architecture, library usage, module responsibilities,
or implementation details to make the document appear complete.

Areas that have not yet been investigated must remain undocumented
as facts until sufficient evidence is available.