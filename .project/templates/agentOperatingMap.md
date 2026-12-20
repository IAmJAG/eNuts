# eNuts Agent Operating Map

- **Purpose:** Route task types to preparation, inspection, implementation or investigation, verification, and documentation actions.
- **Authority:** Operational guide; detailed requirements remain in prerequisites, standards, specifications, and individual rules.

## 1. Operating Model

| Layer | Document | Responsibility |
|---|---|---|
| Orientation | .project/summary.md | Select relevant governance documents |
| Operation | .project/agentOperatingMap.md | Route task types to actions |
| Readiness | .project/prerequisites.md | Mandatory preparation |
| Authority | Individual standards and rules | Binding domain requirements |
| Evidence | Task records, tests, BuildKnowledge, .docs/ | Preserve outcomes and knowledge |

## 2. Universal Workflow

1. Establish the request, scope, task type, and authorization boundary.
2. Verify repository, branch, commit, and relevant changes.
3. Locate source through the preferred inventory and read applicable prerequisites and rules.
4. Inspect callers, contracts, data/state ownership, lifecycle, concurrency, configuration, and tests as relevant.
5. Define acceptance criteria, regression coverage, and verification evidence.
6. Implement or investigate only within authorized scope.
7. Verify criteria and record exact test commands/results.
8. Update affected project knowledge, source documentation, and tracking records.
9. Update the activity log and final report.

## 3. Mutation Routing Matrix

| Task type | Inspect | Verification focus | Records to update |
|---|---|---|---|
| Bug fix | Reproduction, cause, callers, known issues | Regression and adjacent failure paths | Known issues, findings, tests |
| Feature | Requirements, architecture, contracts, integrations | Normal, boundary, invalid, and failure behavior | .docs/, BuildKnowledge, inventory if needed |
| Refactor | Existing behavior, contracts, callers, tests | Preserve behavior and prove regression safety | Docs/knowledge if responsibilities change |
| Interface / contract | All implementers, callers, payloads, serialization | Producer-consumer alignment and compatibility | Interface docs, tests, BuildKnowledge |
| Data / persistence | Models, ownership, storage, migration, recovery | Integrity, compatibility, partial failure | Schema docs, tests, BuildKnowledge |
| UI | State, navigation, signals, thread ownership, themes | State transitions, lifecycle, UI thread, empty/error states | Component docs and tests |
| Config / build / dependency | Defaults, loading, platforms, packaging, CI | Missing/invalid settings and compatibility | Setup docs and BuildKnowledge |
| Test-only | Fixtures, isolation, target behavior | Determinism and meaningful assertions | Test specifications/results |
| Documentation / governance | Authoritative sources, rules, references | Accuracy, path/link and index consistency | Governing docs, rules, indexes, summary |
| Investigation / review | Source, docs, issue history, evidence | Facts vs hypotheses; no unauthorized mutation | Finding records as directed |

## 4. Cross-Cutting Inspection

Check applicable contracts, state ownership, lifecycle, concurrency, Qt signal type, compatibility, failure handling, observability, resource cleanup, and tests.

## 5. Stop and Clarify

Pause when authorization, material requirements, public-contract impact, issue disposition, destructive data changes, or required verification is unclear or blocked.

## 6. Maintenance

Keep the map aligned with current prerequisites, rules, architecture, and recurring task categories. Link to authoritative documents rather than duplicating them.
