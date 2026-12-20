# eNuts Source Inventory

This document defines the scope, generation, and maintenance rules for
`.project/inventory.md`.

The inventory is the generated structural reference for the eNuts codebase.
It answers:

- Where is the relevant source code?
- Which source files and Python declarations exist?
- Where should an implementation task begin its code search?

It is not an architectural knowledge document, project catalogue, build brief,
or documentation index.

**Mandatory:** Read `.project/inventory.md` before searching the source code
for an implementation task. Read `.project/buildKnowledge.md` for the
architectural and technical context needed by that task.

## 1. Relationship with BuildKnowledge

The inventory and BuildKnowledge are complementary references.

- The inventory records the verified structure of the codebase.
- BuildKnowledge records verified understanding of how that code works and
  why it is structured that way.
- BuildKnowledge may refer to inventory paths and declarations.
- The inventory must not duplicate architectural explanations from
  BuildKnowledge.

The inventory is generated from the repository. BuildKnowledge is maintained
from source inspection, implementation, and verified testing.

## 2. Inventory Scope

Include code that is part of the maintained eNuts implementation or its
verification.

### 2.1 Include

- Application and library source code under `src/`.
- Maintained automated tests and test-support code under `.test/`.
- Python source files and their top-level declarations.
- Relevant source subdirectories, preserving their actual repository paths.

### 2.2 Exclude

Do not include the following in the inventory:

- `.project/` — project guidance and reference documents.
- `.docs/` — source-code documentation.
- The separate instructions repository or its build briefs.
- `.scripts/` — repository maintenance, patching, and inventory-generation
  utilities.
- `LOGS/` and other runtime logs.
- Generated output, caches, temporary files, and test-result artifacts.
- `.git/` and repository metadata.
- IDE settings, editor configuration, and unrelated development tooling.
- Binary assets, bundled resources, and other non-source files.
- Any directory or file that is not part of the maintained implementation
  or its automated verification.

The inventory should not become a general-purpose repository tree.

## 3. Inventory Content

The generated inventory must contain:

1. **Source Directory Structure**
   - A directory tree limited to the included code roots.
   - Only directories that contain included source or test code.
   - Only included source files.

2. **Python File Details**
   - The source file path.
   - Top-level classes.
   - Top-level synchronous and asynchronous functions.
   - Top-level constants and global declarations, classified consistently
     with the repository naming conventions.

3. **Declaration References**
   - Each declaration must identify its owning source file.
   - A declaration reference must not point to an empty or fabricated
     documentation path.
   - Where a corresponding source document exists under `.docs/`, its path
     may be shown as a reference. Documentation itself must not be listed
     as inventory content.

Do not add architectural explanations, dependency descriptions, design
rationale, or implementation instructions to generated entries.

## 4. Generation and Maintenance

`.scripts/updateInventory.py` is responsible for generating
`.project/inventory.md`.

- Generate the inventory from the actual repository contents.
- Apply the same inclusion and exclusion policy to the directory tree,
  file details, and any generated change information.
- Do not allow excluded directories or files to reappear through another
  inventory section.
- Do not manually maintain generated directory or declaration listings.
- Regenerate the inventory after source files are added, removed, renamed,
  or moved.
- Keep generation deterministic and independent of the caller's working
  directory.
- Report generation or parsing failures clearly; do not silently represent
  failed inspection as an empty or complete inventory.
- Do not include a repository-wide commit history in the source inventory.

## 5. Accuracy

- Use actual repository paths and declarations.
- Do not infer responsibilities from filenames.
- Do not invent module relationships or documentation paths.
- Keep the inventory structural and concise.
- Record architectural understanding in `.project/buildKnowledge.md`
  instead.

## 6. Required Reading

For implementation work, consult:

1. `.project/inventory.md` — source navigation.
2. `.project/buildKnowledge.md` — verified architectural and technical
   knowledge.
3. The relevant source documentation under `.docs/`.
4. The applicable build brief from the separate instructions repository.