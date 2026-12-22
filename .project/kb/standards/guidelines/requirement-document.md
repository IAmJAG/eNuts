# Requirement Document Guidelines

Rules for writing and maintaining requirement documents under `.docs/`.

## 1. Purpose

Requirement documents capture what a component, feature, or change must do, why it is needed, and how it relates to existing know-what (`kb/kw/`) slices and live source code. They are the authoritative source for functional and non-functional requirements before implementation begins.

## 2. Location

Requirement documents live under `.docs/` following the source hierarchy:

```
.docs/<domain>/<component>/requirement.md
```

For example, a requirement for `src/eNuts/application/__shell.py` maps to `.docs/eNuts/application/shell/requirement.md`.

Do not duplicate requirement content across multiple files. Link to existing requirement documents rather than copying.

## 3. Derivation Rules

Every requirement document must:

- Be derived from an actual need (feature request, bug fix, architectural decision, or compliance constraint), not invented speculatively.
- Ground each requirement in an existing `kb/kw/` slice or live source code where one exists. If no `kw/` slice exists, the requirement must note that the slice is pending creation.
- Reference the source path(s) the requirement applies to, using repository-relative paths.
- Avoid restating implementation details that belong in `kb/kw/` slices; requirements describe *what* and *why*, not *how*.

## 4. Required Sections

1. **Overview** — Describe the component, feature, or change and its intended outcome.
2. **Functional Requirements** — Numbered items (FR-001, FR-002, ...), each testable and unambiguous.
3. **Non-Functional Requirements** — Numbered items (NFR-001, ...) covering performance, reliability, security, maintainability.
4. **Constraints** — Platform, dependency, compatibility, operational, and architectural constraints.
5. **Design Decisions** — Significant decisions with context, options considered, decision, rationale, and consequences.
6. **Related Components** — Table mapping component name, source path, and responsibility.
7. **References** — Links to instructions, acceptance criteria, `kb/kw/` slices, implementation details, and tests.

## 5. Linkage to KW Slices

Each requirement document must link to every `kb/kw/` slice it affects:

- Cite the slice by its `KW_ID` (e.g., `kw-edc865c26c4f`).
- Cite the slice path (e.g., `kb/kw/eNuts/application/shell.md`).
- Note the verification status (`verified`, `drifted`, `unverified`) from the slice's `kb/kw/` entry.

If a requirement contradicts a `kw/` invariant, mark the requirement as `drifted` against that slice and record the contradiction in the design decisions section.

## 6. Maintenance

Update the requirement document when:

- A component is introduced or removed.
- A component's responsibilities or interfaces change.
- A linked `kw/` slice changes its verification status (e.g., `verified` → `drifted`).
- A test or verification approach changes materially.

Documentation maintenance is part of implementation completion.

## 7. Exclusions

Do not use requirement documents under `.docs/` for:

- Build-specific instruction history.
- Acceptance criteria records (those live in `.project/instructions/<session>/acceptance-criteria.md`).
- Inventory generation rules.
- General failure and TODO tracking.
- Accumulated project-wide architecture knowledge (that belongs in `kb/kw/`).