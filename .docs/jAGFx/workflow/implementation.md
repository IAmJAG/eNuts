# Implementation Details

## 1. Architecture Overview
`jAGFx.workflow` is a pure-Python decorator package. Markers live on function objects; ordered name tuples and async preference live on the class. After the outermost `__init__` completes, `_run_workflow` resolves each name on the instance and invokes it sync or via `createTask`.

## 2. Directory & Module Mapping
| Source Path | Documentation Path | Primary Responsibility |
| :--- | :--- | :--- |
| `src/jAGFx/workflow/__workflow.py` | `.docs/jAGFx/workflow/workflow.md` | Decorators, discovery, init boundary |
| `src/jAGFx/workflow/__init__.py` | `.docs/jAGFx/workflow/workflow.md` | Public exports: `workflow`, `workflowMethod` |

## 3. Core Workflows & Data Flow

### Discover mode
1. `@workflow` (no names) calls `_discover_workflows(target)`.
2. `_discover_workflows` iterates `cls.__mro__` (skipping `object`), reads each `base.__dict__`, and collects callables marked with `__jagfx_workflow_method__` or legacy `_w`/`_a` prefixes.
3. First occurrence of a name wins (most-derived first) → stored on the class as `__jagfx_workflow__`.

### Subclass without `@workflow`
1. Root's `__init_subclass__` calls `_prepare_subclass(subclass)`.
2. Subclass `__init__` is wrapped with the construction boundary.
3. If `__jagfx_workflow__` is not set on the subclass's own dict, discovery is run again; any names not already in the inherited tuple are **appended** so new subclass methods run after inherited ones.

### Explicit names
`@workflow("InitializeUI", "LoadState")` stores the given tuple as-is and does not merge with bases. A further subclass may still append via the undecorated path above, or replace entirely by applying `@workflow` again.

### Execution
`_run_workflow(instance)` reads metadata from `type(instance)`, resolves each method with `getattr`, and schedules native async / `async_=True` methods through `utilities.createTask` when a loop is running.
