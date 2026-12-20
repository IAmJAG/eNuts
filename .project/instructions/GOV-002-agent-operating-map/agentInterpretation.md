# Agent Interpretation — GOV-002-agent-operating-map

## Intended Outcome

Design an operational guide that tells an eNuts agent what actions, inspections,
verification, and documentation updates are required for different kinds of
project mutations, then integrate that guide with the existing summary system.

## Task Type

Governance / documentation maintenance.

## Scope

- Add .project/agentOperatingMap.md.
- Add a governing rule and reusable template for the operating map.
- Connect the map to .project/summary.md, .project/rules/summary.md,
  .project/prerequisites.md, .project/readme.md, .project/rules/readme.md,
  .project/rules/templates.md, and .project/templates/projectSummary.md.
- Preserve the distinction between summary as orientation, operating map as
  task routing, prerequisites as mandatory readiness, and individual rules
  as detailed authority.
- Create task traceability records and verify paths and cross-references.

## Constraints

- Do not change application source or behavior.
- Do not regenerate source inventory for documentation-only changes.
- Do not duplicate full domain rules in the operating map.
- Do not weaken user authority, prerequisites, or existing governance.
- Use the current development branch and preserve existing project content.

## Explicit Requirements

- Design the agentOperatingMap.
- Integrate it into the current summary group of files.

## Risks and Verification

- Stale or inconsistent references could leave the map undiscoverable.
- The map could duplicate or contradict existing rules if too prescriptive.
- Verify all new paths, index entries, access order, and authority boundaries.
