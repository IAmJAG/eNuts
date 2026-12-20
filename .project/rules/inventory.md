# eNuts Source & Asset Inventory

This document defines the scope, generation, and maintenance rules for
`.project/inventory.md`.

The inventory is the structural reference for the eNuts repository. It
identifies maintained source code, development tools, tests, configuration,
assets, and other relevant project resources.

It answers:

- Where is the relevant project content?
- Which source files and Python declarations exist?
- Where should implementation and investigation begin?

It is not an architectural knowledge document, build brief, or documentation
index.

**Mandatory:** Read `.project/inventory.md` before searching the source code
for an implementation task. Read `.project/buildKnowledge.md` for the
architectural and technical context needed by that task.

## 1. Relationship with BuildKnowledge

The inventory and BuildKnowledge are complementary references.

- The inventory records the verified repository structure.
- BuildKnowledge records verified understanding of how the code works and
  why it is structured that way.
- BuildKnowledge may refer to inventory paths and declarations.
- The inventory must not duplicate architectural explanations from
  BuildKnowledge.

The inventory is generated from repository contents. BuildKnowledge is
maintained through source inspection, implementation, and verified testing.

## 2. Inventory Scope

Include maintained content that contributes to the implementation,
development, configuration, testing, or operation of eNuts.

### 2.1 Include

- `src/` — application and library source code.
- `.scripts/` — project-maintenance, development, and generation tools.
- `.test/` — maintained tests, fixtures, and test-support code.
- `assets/` — maintained application assets and resources.
- `config/` — application configuration, themes, and related resources.
- `.bin/` — required bundled runtime dependencies and resources.
- Relevant root-level project files.
- Other maintained project directories and files that contribute to
  development, testing, configuration, or runtime operation.

Include both text and binary resources when they are maintained project
content.

### 2.2 Exclude

Do not include:

- `.project/` — project guidance and reference documents.
- `.docs/` — source-code documentation.
- `instructions/` — separate instructions repository and build briefs.
- `.git/` — repository metadata.
- `.github/` — repository hosting, automation, and workflow configuration.
- `.gitignore` — Git file-exclusion rules, not application source or runtime
  configuration.
- `LOGS/`, `logs/`, and other runtime log directories — including diagnostic
  logs retained locally for investigation. Their diagnostic usefulness does
  not make them maintained source or runtime resources.
- `.test/results/` and generated test-result artifacts.
- Python bytecode and cache directories.
- Generated output, temporary files, and build artifacts.
- IDE and editor-specific settings.
- Virtual environments and installed dependency directories.
- Other explicitly identified generated or unrelated content.

Do not exclude a maintained project asset merely because it is binary.

## 3. Inventory Content

The generated inventory must contain:

### 3.1 Directory Structure

- A repository tree containing all included project content.
- Actual repository-relative paths.
- Only directories containing included files.
- Maintained assets, configuration, scripts, tests, and relevant root files.

### 3.2 Python File Details

For every included Python file, record:

- Its repository-relative path.
- Top-level classes.
- Top-level synchronous and asynchronous functions.
- Top-level constants.
- Top-level global declarations.

Classify declarations consistently with `.project/codingStandards.md`.

### 3.3 Documentation References

- Every declaration must identify its owning source file.
- Where a matching document exists under `.docs/`, its path may be included.
- Do not list `.docs/` as inventory content.
- Do not create empty or fabricated documentation references.

Do not add architectural explanations, dependency descriptions, or design
rationale to generated entries.

## 4. Generation and Maintenance

`.scripts/updateInventory.py` generates `.project/inventory.md`.

- Generate the inventory from the actual repository contents.
- Apply the same inclusion and exclusion policy to the directory tree and
  Python declaration scan.
- Do not allow excluded content to reappear through another inventory
  section.
- Do not manually maintain generated directory or declaration listings.
- Regenerate after relevant files or directories are added, removed,
  renamed, or moved.
- Keep the output deterministic.
- Report inspection and parsing failures clearly.
- Never silently represent failed inspection as a complete inventory.
- Do not include repository-wide commit history.

## 5. Execution Contract

The generator defaults to:

`C_TARGET_DIR = "."`

Run it from the eNuts repository root:

`py ./.scripts/updateInventory.py`

The generator must validate that the selected target is an eNuts project
root before writing output.

The target directory may be explicitly changed when intentionally
generating an inventory for another valid project root.

## 6. Accuracy

- Use actual repository paths and declarations.
- Do not infer responsibilities from filenames.
- Do not invent module relationships or documentation paths.
- Keep the inventory structural and concise.
- Record architectural understanding in `.project/buildKnowledge.md`.

## 7. Required Reading

For implementation work, consult:

1. `.project/inventory.md` — repository navigation.
2. `.project/buildKnowledge.md` — verified architectural and technical
   knowledge.
3. `.project/codingStandards.md` — naming and coding conventions.
4. Relevant source documentation under `.docs/`.
5. The applicable build brief from the separate instructions repository.