# fluxCore.policy — documentation

**Source of truth:** `src/fluxCore/policy/` on `development`.

Design drafts are not authoritative. Where they disagree with the code, the code wins.

## Active (mirrors source)

| Document | Role |
|----------|------|
| `requirement.md` | What the package does, from the code |
| `implementation.md` | How the modules fit together |
| `dcPolicy.md` | L1 buffer (`DCPolicy`) |
| `dcPolicyCore.md` | L2 core (`DCPolicyCore`) |
| `policyOption.md` | `PolicyOptions` |
| `utilities.md` | Backbone helpers and defaults |
| `vocabulary/` | `Vocabulary` / `VocabularyItem` |

## Working design

| Document | Role |
|----------|------|
| `gameObject/requirements.md` | Evolving input/output requirements for the game-object detection policy |
| `gameObject/design.md` | Evolving policy-boundary design; not a frozen architecture |

The game-object policy source directory is currently empty/obsolete and is not represented as an implemented package. These documents describe the intended policy contract only.

## Reference only

| Document | Role |
|----------|------|
| `design.md` | Prior design draft. Not the source of truth. |
| `term-store.md` | Prior terminology. Not the source of truth. |

Archived v2 docs remain under `.docs/_archive/fluxCore/policy/`.
