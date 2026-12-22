# Agent Interpretation — Session: <kilo-session-name>

## 1. Original Instructions

Verbatim input from the user instruction (see `original-instructions.md`).

## 2. Implementation Plan

### Phase 1 — <Phase Name>

- **Operation:** `<category>:<action>` targeting `<KW_ID or standard ID>`
- **Assertions:** `<sorted assertion list>`
- **OP_ID:** `op-<sha256 prefix>`
- **KB_ID:** `kb-<sha256 prefix>`
- **Test:** `<programmatic test command>`

### Phase 2 — <Phase Name>

- ...

## 3. New Operations Requiring Approval

| OP_ID | Category | Action | Target | Assertions | Status |
|-------|----------|--------|--------|------------|--------|
| `op-...` | `<cat>` | `<action>` | `kw-...` | `<sorted>` | `pending`\|`approved`\|`rejected` |

## 4. Requirements Written to `.docs/`

| Requirement ID | File Path | Summary |
|----------------|-----------|---------|
| `<req-id>` | `.docs/.../requirement.md` | `<one-line summary>` |

## 5. Acceptance Criteria

| AC-ID | Criterion | Test Plan | Status |
|-------|-----------|-----------|--------|
| `AC-001` | `<description>` | `<command>` | `not-run` |

## 6. Test Plan

| Criterion | Test Command | Expected Result | Evidence Path |
|-----------|--------------|-----------------|---------------|
| `AC-001` | `<command>` | `<pass criteria>` | `<path>` |

## 7. Mandatory Approval Gate

No operation may be inserted into `agentKBOperationMap.json`, no permanent `OP_ID` may be generated, and no implementation phase may begin until the above items have received explicit approval (or explicit rejection).