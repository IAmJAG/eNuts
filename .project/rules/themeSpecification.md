# Theme Specification Rules

This document governs `.project/themeSpecification.md`.

## Purpose

Maintain the authoritative technical specification of the eNuts theme
system.

The specification describes theme architecture, configuration, resource
organization, loading behavior, and application integration.

It must remain consistent with the actual implementation.

## Accuracy and Evidence

- Base technical descriptions on inspected source code and configuration.
- Distinguish implemented behavior from intended or proposed behavior.
- Do not document assumptions as verified implementation details.
- Keep source paths and configuration references accurate.
- Identify behavior that has not been verified.
- Do not claim that a feature or capability exists without implementation
  evidence.

## Specification Scope

Maintain relevant information about:

- Theme resource and directory organization.
- Palette and theme configuration formats.
- Stylesheet organization and loading.
- Theme discovery and selection.
- Keyword substitution and stylesheet composition.
- Application integration and configuration.
- Theme-specific options and their resolution.
- Relevant dependencies and constraints.

Only document areas supported by the implementation or explicitly
identified as planned behavior.

## Maintenance Triggers

Review and update the specification when changes affect:

- Theme directory organization.
- Palette or configuration formats.
- Theme discovery or loading.
- Stylesheet processing or substitution.
- Application theme integration.
- Theme-specific option storage or resolution.
- Supported theme behavior or constraints.

A change to theme-related implementation must trigger a review of the
specification for accuracy.

## Source Documentation Relationship

This document describes the theme system as a whole.

Detailed source-code documentation belongs in `.docs/`.

Avoid duplicating class-level or function-level documentation here.
Reference the relevant `.docs/` documents when additional implementation
details are needed.

## Historical and Proposed Behavior

Do not silently replace historical descriptions with assumptions.

When documenting planned or proposed behavior:

- Identify it as planned or proposed.
- Keep it separate from implemented behavior.
- Do not describe it as available functionality.
- Update its status when implementation and verification are complete.

## Verification

Before considering a specification update complete:

1. Inspect the affected implementation and configuration.
2. Verify the documented behavior against the source.
3. Check that referenced paths exist.
4. Check that related `.docs/` references remain accurate.
5. Identify any remaining assumptions or unverified behavior.

The specification must not claim a verification result that was not
actually established.