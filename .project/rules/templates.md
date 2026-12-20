# Document Templates Rules

This document governs the reusable templates under
`.project/templates/`.

## 1. Purpose

Templates provide reusable starting formats for project records,
source-code documentation, requirements, implementation details,
testing, and investigation records.

Templates support consistent documentation without imposing
unnecessary or irrelevant sections.

## 2. Template Collection

The following templates are maintained:

| Template | Purpose |
|---|---|
| `sourceCodeDocumentation.md` | Source-code and component documentation |
| `requirements.md` | Requirements and design specifications |
| `implementationDetails.md` | Implementation architecture and behavior |
| `acceptanceCriteria.md` | Task completion and verification conditions |
| `testSpecification.md` | Automated test specifications |
| `testResult.md` | Actual test execution results |
| `failureReport.md` | Failure and investigation findings |
| `blockerReport.md` | Work-blocking conditions |
| `todo.md` | Approved or explicitly deferred future work |
| `ignoredIssue.md` | User-approved ignored findings |
| `instructionRecord.md` | Instruction record overview and references |
| `activityLog.md` | Chronological task activity and decision journal |
| `finalReport.md` | Task outcome, evidence, and acceptance summary |
| `projectSummary.md` | Agent map of the entire `.project/` directory |

## 3. Maintenance

- Keep templates aligned with current project standards.
- Include templates for recurring documentation needs.
- Prefer practical, concise templates.
- Do not require irrelevant sections in every document.
- Preserve useful information when revising a template.
- Update examples when naming conventions or document locations change.
- Ensure referenced template paths exist.
- Avoid duplicating governance rules inside templates.
- Keep templates consistent with their corresponding governing rules.

## 4. Usage

Templates are guidance and starting points, not mandatory document layouts.

Adapt each template to the actual task or component.

Remove sections that do not apply and add relevant information when
necessary.

Do not create empty sections merely to preserve a template's structure.

## 5. Governance

The corresponding document or workflow rule remains authoritative
for the requirements of each document type.

Templates must not weaken, replace, or contradict those rules.

When a template conflicts with a governing rule, follow the governing
rule and revise the template.

## 6. Collection Maintenance

When a template is introduced, renamed, or removed:

- Update this document.
- Update references in applicable governing rules.
- Update references in project governance documentation.
- Verify that all referenced template paths exist.