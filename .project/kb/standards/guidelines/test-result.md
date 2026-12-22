# Test Result Guidelines

Format, required fields, and how results feed verification status back into `kb/kw/` and the operation map.

## 1. Purpose

Test results record the outcome of executing a programmatic test plan associated with an acceptance criterion. They provide the evidence that determines whether a criterion passes or fails, and they drive updates to `kb/kw/` verification status and `agentKBOperationMap.json` assertions.

## 2. Location

Test result files live under:

```
.project/instructions/<kilo-session-name>/test-results/
```

One file per test execution, named `<criterion-id>-<timestamp>.md` (e.g., `AC-001-20261222T113400Z.md`).

## 3. Required Fields

Each test-result document must contain:

| Field | Description |
|-------|-------------|
| `criterion_id` | The acceptance criterion ID (e.g., `AC-001`). |
| `session` | The Kilo session name. |
| `timestamp` | ISO 8601 UTC timestamp of test execution. |
| `test_command` | The command or script executed. |
| `exit_code` | Numeric exit code (0 = success, non-zero = failure). |
| `stdout_summary` | Brief summary of standard output. |
| `stderr_summary` | Brief summary of standard error, if any. |
| `result` | `pass`, `fail`, `error`, or `blocked`. |
| `evidence_path` | Path to raw test output artifact, if any. |
| `notes` | Optional human-readable notes. |

## 4. Format Example

```markdown
# Test Result — AC-001

| Field | Value |
|-------|-------|
| criterion_id | AC-001 |
| session | ses_d7c963ed0ffeedUqg2xN8Qghkv |
| timestamp | 2026-12-22T11:34:00Z |
| test_command | python .scripts/updateInventory.py --validate |
| exit_code | 0 |
| stdout_summary | Inventory validated successfully; 147 Python files parsed. |
| stderr_summary | |
| result | pass |
| evidence_path | .project/instructions/ses_.../test-results/AC-001-20261222T113400Z.out |
| notes | All source files parse without syntax errors. |
```

## 5. Feeding Results Back to KB

### 5.1 Update `kb/kw/` Verification Status

When a test result affects a `kb/kw/` slice:

- If the test passes and the slice's code and docs remain aligned: set `verification_status` to `verified`.
- If the test fails because source code contradicts documentation: set `verification_status` to `drifted` and record the contradiction in the slice's verification section.
- If the test cannot run because only one of `.src/` or `.docs/` exists: set `verification_status` to `unverified`.

### 5.2 Update `agentKBOperationMap.json`

When a test result affects an operation's assertions:

- `code_matches_docs`: Set to false if the slice verification status is `drifted`; true if `verified`.
- `sections_present`: Set based on whether the slice contains all required `distill_sections`.
- `shorter_than_source`: Set based on slice line count vs. combined raw input line count.
- `typecheck_pass`, `export_valid`, `call_pattern_documented`, etc.: Set based on the specific test outcome.

Record the update as a new operation entry or modify the existing operation's assertions array. Do not delete historical assertion values; append a timestamped note if needed.

### 5.3 Content Hash Refresh

After any `kb/kw/` slice is modified based on test results, recompute its `content_hash` (full sha256 of the slice file bytes) in `agentKBOperationMap.json`. The `KW_ID` remains unchanged unless the locators themselves change.

## 6. Exclusions

Do not record:

- Build history or CI pipeline metadata unrelated to a specific criterion.
- General failure and TODO tracking.
- Ad-hoc manual observations without a corresponding criterion ID.