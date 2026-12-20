# Coding Standards — Maintenance Rules

This document governs `.project/codingStandards.md`.

## 1. Source of Truth

- `.project/codingStandards.md` is the sole authoritative document for naming conventions and coding style.
- Do not maintain separate competing naming-convention or coding-style standards.
- Repository conventions take precedence over older uploaded documents, copied guidelines, or external conventions.
- Existing code is evidence of established behavior, but isolated inconsistencies in source files do not automatically establish a new standard.

## 2. Updating the Standard

When proposing a change:

1. Inspect the relevant current repository code.
2. Identify whether the proposed convention is already established or is a new convention.
3. Check for conflicts with the existing sections of `.project/codingStandards.md`.
4. Preserve compatible existing conventions.
5. Explain the reason and impact of any proposed change.
6. Update this document only when its maintenance or application rules need to change.

Do not silently change a convention because an external style guide recommends a different approach.

## 3. Conflict Resolution

When sources disagree, use this precedence:

1. Explicit user-approved project decisions.
2. Current repository conventions and implementation.
3. `.project/codingStandards.md`.
4. Older uploaded or copied standards.
5. General language or framework conventions.

If repository behavior is inconsistent or the intended convention cannot be established, report the ambiguity instead of inventing a rule.

## 4. Applying the Standard

- Read `.project/codingStandards.md` before implementing or refactoring code.
- Apply the relevant naming and style rules to new code.
- Preserve framework-required names and explicitly authorized exemptions.
- Do not rename unrelated existing code merely to make a change appear comprehensive.
- When modifying existing code, keep the change within the requested scope unless broader cleanup is approved.

## 5. Consolidation and References

- References to the former separate naming and coding-style documents must be migrated to `.project/codingStandards.md`.
- The former `.project/rules/namingConventions.md` and `.project/rules/codingStyle.md` must not remain active competing rule sources after migration.
- Other project rules and build briefs must reference the consolidated document.
- Do not delete the old documents until their references have been checked and migrated.

## 6. Verification

After changing this standard or its references:

- Search the project documentation for references to the old naming and coding-style files.
- Confirm that new references point to `.project/codingStandards.md`.
- Check that no rule or build brief still treats the old files as authoritative.
- Review the resulting changes for conflicting or duplicated guidance.