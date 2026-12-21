# Prerequisites & Constraints

## Agent Constraints
- **OS detection & cache:** Detect and cache the operating system at session start; never run OS-mismatched shells/commands (e.g., no `bash`-only commands on Windows).
- **Minimal KB loading:** Do not load full `.docs/` files into task context when a `kb/kw/` slice exists.
- **Cache discipline:** Honor `kb/lru-state.json` (`N_RELOAD` and `member_hashes`) as file-authoritative mirrors.

## Project Constraints
- **Remote process images:** Images from remote processes must **not** pass through the IPC queue; allocate shared memory and send only the handle/metadata through the queue.
- **Authority order:** Live code and `kb/kw/` invariants supersede `kb/kh/` notes.
