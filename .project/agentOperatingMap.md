# eNuts Agent Operating Map

- **Purpose:** Route each task from the user's instruction to the right preparation, inspection, implementation or investigation, verification, and documentation actions.
- **Authority:** Operational routing guide. Detailed requirements remain in the linked governance documents and rules.
- **Use with:** Read .project/summary.md first for document selection, then this map for workflow. Neither replaces .project/prerequisites.md.

## 1. Operating Model

| Layer | Authoritative document | Agent use |
|---|---|---|
| Orientation | .project/summary.md | Understand .project/ and select relevant records |
| Operation | .project/agentOperatingMap.md | Determine actions and inspections required for the task type |
| Readiness | .project/prerequisites.md | Satisfy mandatory preparation and readiness gates |
| Authority | Individual standards, specifications, and .project/rules/ | Follow detailed domain requirements |
| Evidence | Task records, tests, .project/buildKnowledge.md, .docs/ | Preserve outcomes and reusable verified knowledge |

If this map conflicts with a governing rule, prerequisite, standard, or user instruction, follow the higher authority and update this map when appropriate. This map does not authorize scope changes, issue disposition, or implementation that the user has not authorized.

## 2. Universal Workflow

Apply the relevant steps to every task. A step may be marked not applicable only with a brief reason.

### Step 1 — Establish the request and authority

1. Identify the requested outcome and preserve the user's original wording in the task record when required.
2. Classify the work: implementation, investigation, documentation/governance, testing, or a combination.
3. Identify scope, exclusions, affected areas, dependencies, and ambiguity.
4. Separate explicit requirements, agent-proposed criteria, and user-approved decisions.
5. Do not treat a request to inspect, diagnose, or recommend as authorization to change application behavior.
6. Ask for clarification when a material decision, missing requirement, or scope ambiguity cannot safely be resolved.

Read the applicable rules for instructions, acceptance criteria, and build briefs.

### Step 2 — Establish the repository baseline

1. Confirm repository, target branch, working state where accessible, and current commit.
2. Compare the current commit with the last recorded checkpoint; inspect intervening commits and relevant diffs when they differ.
3. Preserve unrelated user changes. Do not overwrite or reset work merely to obtain a clean baseline.
4. If the baseline or working state cannot be inspected, record the limitation and do not claim it was verified.
5. Before source search, check .docs/inventory.md as the preferred documentation locator. If it does not exist, use .project/inventory.md for source and asset locations. Do not invent paths or symbols from filenames alone.

Read .project/rules/inventory.md when inventory generation or maintenance is relevant.

### Step 3 — Select mandatory and task-specific guidance

1. Read .project/prerequisites.md before implementation.
2. Read .project/inventory.md, .project/buildKnowledge.md, .project/codingStandards.md, and .project/documentationStandards.md as required by the prerequisites.
3. Read the task instruction and acceptance criteria.
4. Open only the domain rules and source documentation relevant to the task; do not read the entire governance tree by default.
5. Read relevant known issues and tracking records when the affected area or task makes them applicable.
6. Record why a mandatory item is not applicable or why it is blocked. Do not silently skip it.

### Step 4 — Inspect before changing

Inspect the implementation and its actual relationships, not only the target file.

For affected behavior, trace as applicable:

- Callers, callees, implementations, subclasses, and other consumers.
- Public interfaces, message/event payloads, serialization, and compatibility.
- Ownership and lifecycle of state, objects, threads, processes, and resources.
- Initialization, normal operation, error handling, shutdown, and cleanup.
- Configuration inputs, defaults, platform conditions, and feature flags.
- Existing tests, fixtures, test helpers, and documented limitations.
- Relevant .docs/ and BuildKnowledge entries.

Use .project/inventory.md to locate candidates, then verify actual source and execution paths. Do not infer behavior from names or stale documentation.

### Step 5 — Define acceptance and verification

1. Create or update task-specific acceptance criteria according to .project/rules/acceptanceCriteria.md.
2. Make each criterion observable and traceable.
3. Map criteria to automated tests where practical; define manual or alternative evidence where automation is not practical.
4. Identify regression cases and failure boundaries before implementation.
5. Obtain user approval for material scope changes, unresolved design choices, or assumptions that change observable behavior.
6. Establish the relevant pre-change test baseline and record exact commands and outcomes.

Read .project/rules/testing.md and .project/rules/acceptanceCriteria.md.

### Step 6 — Implement or investigate within authorized scope

For implementation:

- Make the smallest coherent change that satisfies the approved scope.
- Preserve existing architecture, public contracts, naming conventions, and coding style unless the task explicitly authorizes changing them.
- Follow .project/codingStandards.md; do not normalize unrelated legacy code.
- Keep error handling, logging, lifecycle, threading, and platform behavior consistent with established project patterns.
- Do not introduce speculative abstractions, dependencies, or unrelated cleanup.
- Update tests alongside behavior changes.

For investigation-only work:

- Gather evidence and answer the stated questions.
- Do not modify application behavior unless the user separately authorizes implementation.
- Distinguish observed facts, verified causes, hypotheses, and unknowns.

For documentation/governance-only work:

- Verify statements against the current authoritative source.
- Update the governing document and its references; do not alter application behavior unless separately authorized.

### Step 7 — Verify independently

1. Run the most targeted relevant tests first, then broader regression tests when feasible.
2. Verify each acceptance criterion against its defined evidence.
3. Check relevant failure, boundary, compatibility, lifecycle, and integration cases.
4. Run applicable formatting, static, import, documentation-link, or consistency checks.
5. Record exact commands, environment constraints, actual results, and tests not run.
6. Do not report a test as passing unless it was executed successfully.
7. Re-inspect the final diff for unintended changes, missing references, and scope drift.

Read .project/rules/testing.md.

### Step 8 — Maintain project knowledge and records

Update only the records affected by the work:

| Change or discovery | Update |
|---|---|
| Source structure or declarations changed | Regenerate .project/inventory.md with .scripts/updateInventory.py |
| Reusable architecture, lifecycle, dependency, integration, or debugging knowledge discovered or corrected | .project/buildKnowledge.md |
| Component responsibilities, requirements, interfaces, or implementation details changed | Relevant .docs/ document |
| Recognized ongoing technical issue or changed issue status | .project/knownIssues.md |
| New finding requiring investigation or user disposition | .project/failuresAndBlocks.md |
| User explicitly selects Ignore | .project/ignoredIssues.md |
| User explicitly selects Move to TODOs or explicitly defers work | .project/todos.md |
| Governance document, rule, template, or directory role changed | .project/summary.md, this map, relevant rules/indexes/templates |

Do not independently move findings between tracking documents or mark an issue ignored/deferred. The user's disposition controls those transitions.

### Step 9 — Report completion accurately

1. Update the append-only task activity log with meaningful decisions, actions, verification, and status changes.
2. Update acceptance criteria with evidence-backed statuses.
3. Write the task final report using .project/rules/instructions.md and .project/templates/finalReport.md.
4. Distinguish implementation status, verification status, and user acceptance.
5. List tests executed and not executed, remaining risks, blockers, and decisions requiring the user.
6. Refresh .project/summary.md only when its paths, roles, access guidance, or status snapshot materially changed.

A conversational completion message does not replace the task's final report when a task record exists.

## 3. Mutation Routing Matrix

Use the relevant row in addition to the universal workflow. Tasks often span more than one category.

| Task type | Inspect before change | Required implementation / verification focus | Documentation and records |
|---|---|---|---|
| Bug fix | Reproduction path, logs/errors, callers, state transitions, known issues, regression tests | Confirm failure and supported cause; add regression test; verify fix and nearby failure paths | Update known issue status only with evidence; record new findings for user disposition |
| New feature | Requirements, neighboring features, architecture boundaries, interfaces, UI/service integration, configuration, test patterns | Define acceptance behavior; cover normal, boundary, invalid, and failure paths; verify integration and backward compatibility | Update relevant .docs/, BuildKnowledge, inventory when structure/declarations change, and task records |
| Refactor | Existing behavior, public contracts, callers/implementers, dependency graph, tests, lifecycle | Preserve observable behavior unless authorized otherwise; establish baseline; use characterization/regression tests; compare before/after | Update docs where responsibilities or design changed; record reusable patterns |
| Interface or contract change | Interface definitions, all implementations, callers/consumers, message schemas, serialization, adapters, version assumptions | Update producer and consumer sides coherently; verify compatibility, payload validation, error behavior, and cross-boundary integration | Update interface docs, BuildKnowledge, and affected acceptance/tests |
| Data or persistence change | Data models, ownership, read/write paths, serialization, storage formats, migration/reset behavior, fixtures | Preserve data integrity; consider old/new data compatibility, partial failure, corruption, and recovery; test lifecycle and migrations | Document schema/format and migration behavior; update BuildKnowledge and tests |
| UI or interaction change | Page/widget hierarchy, navigation, state ownership, signals/slots, event flow, themes/QSS, UI tests | Verify state transitions, empty/loading/error states, responsiveness, lifecycle, and thread affinity | Update component .docs/; distinguish PySide6 Signal behavior from jAGFx Signal behavior |
| Configuration, build, or dependency change | Config loading/defaults, environment/platform branches, dependency usage, packaging/build scripts, CI | Verify defaults, missing/invalid settings, supported platforms, startup/build behavior, and compatibility | Update configuration/build docs, BuildKnowledge, and setup instructions |
| Test-only change | Test conventions, fixtures, isolation, target behavior, existing assertions | Ensure assertions prove behavior rather than implementation details; verify determinism and intended tests execute | Update test specifications/results and task records as applicable |
| Documentation or governance change | Authoritative source, current hierarchy, governing rules, links, templates, affected indexes | Preserve authority boundaries; validate paths, references, consistency, and factual status; avoid unrelated source changes | Update document, governing rule, index, template, summary/map, and task records as applicable |
| Investigation or review | Relevant source/docs, issue history, reproduction evidence, test results | Answer requested questions; label evidence vs hypothesis; no implementation without authorization | Record persistent findings only as directed or required by the task; user owns disposition |

## 4. Cross-Cutting Inspection Checklist

Apply only the items relevant to the affected path, and record exclusions where they matter.

- **Contracts:** Are public APIs, interfaces, event names, payloads, and consumers still aligned?
- **State and data:** Who owns state? Where is it created, mutated, persisted, and released?
- **Lifecycle:** Are initialization, repeated use, failure, shutdown, and cleanup safe?
- **Concurrency:** Which thread/process owns each operation? Are messages and signals safe across boundaries?
- **Qt integration:** Is the signal a PySide6 Signal or a jAGFx Signal? Are UI updates marshalled to the correct thread?
- **Compatibility:** Are existing callers, persisted data, configurations, platforms, and external tools affected?
- **Failure handling:** Are exceptions, timeouts, invalid input, partial operations, and recovery paths covered?
- **Observability:** Are logs useful and compatible with supported consoles/platform encodings?
- **Resources:** Are files, sockets, processes, widgets, buffers, and other resources released deterministically?
- **Tests:** Do tests cover acceptance behavior and regression boundaries without depending on incidental internals?

## 5. Stop, Clarify, or Escalate

Pause the affected work and seek user direction when:

- The request does not authorize the proposed mutation.
- A material requirement or design decision is ambiguous.
- A change would break or redefine a public contract beyond the approved scope.
- A finding requires Ignore or Move to TODOs disposition.
- A prerequisite or verification requirement is blocked in a way that affects correctness.
- The implementation would require destructive data changes, broad unrelated refactoring, or a material dependency/platform change not authorized by the user.

Safe inspection and evidence gathering may continue when it does not cross the authorization boundary.

## 6. Maintenance

Maintain this map when task categories, mandatory workflows, project architecture boundaries, or authoritative document paths change.

- Keep it procedural and concise; link to authoritative rules instead of copying their full contents.
- Update the mutation routing matrix when a new recurring change category or verification concern is introduced.
- Keep all referenced paths valid.
- Do not use this map to weaken prerequisites, coding/documentation standards, testing rules, or user authority.
- Use .project/rules/agentOperatingMap.md for maintenance requirements and .project/templates/agentOperatingMap.md as the starting structure.
