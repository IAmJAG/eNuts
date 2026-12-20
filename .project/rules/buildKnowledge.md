# eNuts Build Knowledge

This document defines the purpose, scope, and maintenance rules for
`.project/buildKnowledge.md`.

BuildKnowledge is the accumulated, reusable technical understanding of
the eNuts codebase. It explains how the implementation works, how its
parts interact, and why established technical decisions and patterns exist.

**Mandatory:** Read `.project/buildKnowledge.md` before implementation work.
Also read `.project/inventory.md` to locate the relevant source code.

## 1. Relationship with the Inventory

The inventory and BuildKnowledge have separate responsibilities.

- `.project/inventory.md` is the generated structural reference.
- `.project/buildKnowledge.md` is the maintained architectural and technical
  reference.

The inventory answers where code is located and which declarations exist.
BuildKnowledge explains how those components behave and interact.

BuildKnowledge extends the inventory with verified understanding. It must
not reproduce the complete directory tree or declaration listings.

Use actual paths from the inventory when referring to implementation
locations.

## 2. What to Document

Record knowledge that can help a future implementation avoid rediscovery,
incorrect assumptions, and regressions.

### 2.1 Architecture and Runtime

Document verified information about:

- Application architecture and subsystem boundaries.
- Startup, initialization, shutdown, and cleanup sequences.
- Threading and asynchronous execution.
- Process boundaries and inter-process communication.
- Data flow and control flow.
- Ownership of state, resources, and lifecycle responsibilities.

### 2.2 Libraries and Frameworks

For each relevant library or framework, record:

- Where it is used.
- Its actual responsibility in eNuts.
- How it is configured and initialized.
- Its lifecycle and integration requirements.
- Important constraints and compatibility considerations.
- Relevant tests and known failure modes.

Do not merely list dependencies. Explain their actual use in the project.

### 2.3 Module Responsibilities and Interactions

Document significant modules and subsystems, including:

- Their verified responsibilities.
- Public interfaces and contracts.
- Dependencies and collaboration with other components.
- Important messages, events, and data structures.
- Resource and lifecycle ownership.
- Boundaries that must be preserved.

Refer to `.project/inventory.md` for source locations.

### 2.4 Project Patterns and Conventions

Record established implementation patterns for:

- UI construction and event handling.
- Services and dependency management.
- Messaging and communication.
- Persistence and storage.
- Configuration.
- Error handling and logging.
- Testing and validation.
- Threading and process coordination.

Explain when and why a pattern is used. Do not turn this section into
a duplicate of `.project/codingStandards.md`.

### 2.5 Architecture Decisions and Rationale

For significant technical decisions, capture:

- The problem or constraint.
- The selected approach.
- Alternatives considered, when known.
- The reason for the decision.
- Consequences and trade-offs.
- Related implementation locations.

Distinguish documented decisions from inferred explanations.

### 2.6 Testing and Debugging Knowledge

Record useful information about:

- Test commands and execution requirements.
- Fixtures and reusable test helpers.
- Synthetic data and test strategies.
- Integration boundaries.
- Diagnostics and troubleshooting.
- Important failure cases and lessons learned.

Do not claim a test was executed unless it was actually run.

### 2.7 Limitations and Lessons

Record verified:

- Technical limitations.
- Fragile integration points.
- Known edge cases.
- Unresolved technical debt.
- Compatibility constraints.
- Lessons that should influence future implementation.

Do not silently convert an unverified suspicion into an established fact.

## 3. Evidence and Accuracy

Every entry must be grounded in source inspection, executed tests, reliable
project documentation, or an explicitly identified decision.

Classify uncertain information clearly:

- **Verified:** Confirmed by source inspection, execution, or authoritative
  project documentation.
- **Inferred:** A reasoned interpretation that has not yet been confirmed.
- **Unverified:** Requires further investigation.
- **Obsolete:** Retained temporarily for historical context but no longer
  describes current behavior.

Do not invent technical findings to make this document appear complete.

When implementation contradicts an existing entry, investigate and update
the entry to reflect verified current behavior.

## 4. Maintenance During Implementation

BuildKnowledge must be maintained throughout implementation, not only
after a build is completed.

When working on a build, enhancement, or correction:

1. Read the relevant existing knowledge before implementation.
2. Verify relevant statements against the current source.
3. Record newly discovered reusable technical knowledge.
4. Correct outdated or contradicted information.
5. Record important constraints and decisions while they are still clear.
6. Update the document before completing the implementation task.

Do not record temporary task instructions or duplicate the build brief.

## 5. Organization

Organize knowledge by architectural subject and subsystem.

Prefer updating an existing relevant section over creating duplicate entries.

Use source paths from `.project/inventory.md` to identify implementation
locations.

Keep task-specific findings when they provide useful historical context.
Promote broadly reusable findings into the appropriate permanent section.

## 6. Initial State

Do not fabricate architecture, library usage, module responsibilities,
or implementation details.

Populate this document through source inspection and executed tests.
Clearly identify areas that have not yet been investigated.