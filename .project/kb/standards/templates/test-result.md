# Test Result — <criterion-id>

| Field | Value |
|-------|-------|
| criterion_id | `<criterion-id>` |
| session | `<kilo-session-name>` |
| timestamp | `<ISO-8601-UTC>` |
| test_command | `<executed command>` |
| exit_code | `<0\|non-zero>` |
| stdout_summary | `<brief summary>` |
| stderr_summary | `<brief summary or empty>` |
| result | `pass`\|`fail`\|`error`\|`blocked` |
| evidence_path | `<path to raw output or empty>` |
| notes | `<optional human-readable notes>` |

## KB Feedback

- **Verification status update:** `verified`\|`drifted`\|`unverified`
- **Affected KW_ID:** `kw-...`
- **Assertion updates:** `code_matches_docs`\|`sections_present`\|`shorter_than_source`\|`typecheck_pass`\|...
- **Content hash refreshed:** `<full sha256 hex or empty>`