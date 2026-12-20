# Activity Log — <Task ID>

Append-only chronological journal of meaningful task events.

Update this log at meaningful state transitions. Do not record every
trivial file read or every conversational sentence. Prefer events that
change understanding, scope, decisions, implementation, verification, or
task status.

## Events

### ACT-001 — <Short title>

- **Timestamp:** YYYY-MM-DD HH:MM (timezone if relevant)
- **Actor:** User / Agent / Tool
- **Event type:** Instruction / Clarification / Decision / Interpretation /
  Action / Verification / Report / Status change / Other
- **Source:** Related message, instruction file, or prior event ID
- **User input:** Exact wording when a new instruction or decision is relevant
- **Agent interpretation:** Articulated understanding of the input or state
- **Decision status:** Proposed / Approved / Rejected / Superseded /
  Unresolved / Not applicable
- **Action:** What the agent planned or performed
- **Target:** Files, components, or resources involved
- **Result:** Actual outcome, including failures or blockers
- **Evidence:** Links to diffs, test results, logs, or other records
- **Related IDs:** Acceptance criteria, findings, TODOs, or other references

### ACT-002 — <Short title>

- **Timestamp:**
- **Actor:**
- **Event type:**
- **Source:**
- **User input:**
- **Agent interpretation:**
- **Decision status:**
- **Action:**
- **Target:**
- **Result:**
- **Evidence:**
- **Related IDs:**

## Notes

- Event IDs are stable within the task. Do not renumber earlier events.
- Preserve the agent's articulated interpretations, decisions, and action
  summaries — not private hidden reasoning.
- When the user clarifies or decides, record both the user input and the
  agent's understanding of that input.
- Link related acceptance criteria, findings, and test results where useful.
