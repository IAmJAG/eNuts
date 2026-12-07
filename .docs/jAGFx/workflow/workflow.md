## Overview & Design Context
Class-level post-construction workflow system. `@workflow` installs an `__init__` boundary that runs marked methods after construction; `@workflowMethod` marks individual methods. Discover mode walks the full MRO so base and subclass workflow methods are both recognized.
* **Design Decision / Deviation Notes:** Discovery intentionally inspects `cls.__mro__` (not only `cls.__dict__`) so inherited and subclass-defined `@workflowMethod` names participate. Undecorated subclasses that add new marked methods have those names appended to inherited metadata in `_prepare_subclass`. Explicit `@workflow("A", "B")` on a subclass still replaces metadata rather than merging.

---

## Functions

### `workflowMethod(method=None, *, async_=False)`
- **Arguments:** `method` (callable | None) - method to mark; `async_` (bool) - schedule non-native methods asynchronously.
- **Returns:** Decorated method or decorator.
- **Behavior:** Sets `__jagfx_workflow_method__` (and optional async flag) on the underlying function.

### `_discover_workflows(cls)`
- **Arguments:** `cls` (type) - class to scan.
- **Returns:** `tuple[str, ...]` - unique workflow method names, most-derived first.
- **Behavior:** Walks `cls.__mro__` and collects methods marked with `@workflowMethod` or legacy `_w`/`_a` prefixes. Each name is recorded once.

### `_run_workflow(instance)`
- **Arguments:** `instance` (object) - constructed instance.
- **Returns:** None.
- **Behavior:** Invokes each name stored on `type(instance).__jagfx_workflow__` synchronously or via the event loop according to native async / decorator / legacy rules.

### `_prepare_subclass(cls)`
- **Arguments:** `cls` (type) - newly created subclass of a `@workflow` root.
- **Returns:** None.
- **Behavior:** Wraps subclass `__init__` with the construction boundary. If the subclass did not apply `@workflow` itself, appends any newly discovered workflow method names (including subclass-local ones) to inherited metadata.

### `_wrap_init(cls, original_init)` / `_install_subclass_hook(cls)`
- **Behavior:** Install outermost-init guard and propagate the boundary through `__init_subclass__` without touching QObject metaclasses.

### `workflow(*args, async_=True)`
- **Arguments:** Either a class, or zero or more explicit method name strings; `async_` controls legacy `_a` scheduling.
- **Returns:** Decorated class or class decorator.
- **Behavior:** Stores workflow metadata (explicit names or MRO discovery result), wraps `__init__`, and installs subclass propagation.

---

## Constants & Globals

### `_WORKFLOW_METHOD` / `_WORKFLOW_METHOD_ASYNC` / `_WORKFLOW_METADATA` / `_WORKFLOW_ASYNC` / `_WORKFLOW_GUARD` / `_WORKFLOW_INIT_WRAPPED` / `_WORKFLOW_SUBCLASS_WRAPPED`
- **Type:** `str`
- **Value / Description:** Attribute keys used for markers, metadata, and wrap guards.

### `_SYNC_WF_PREFIX` / `_ASYNC_WF_PREFIX`
- **Type:** `str`
- **Value / Description:** Legacy `"_w"` / `"_a"` name prefixes still accepted by discovery.

## Sample Usage

```python
from jAGFx.workflow import workflow, workflowMethod

@workflow
class Base:
    @workflowMethod
    def InitializeUI(self) -> None: ...

class Child(Base):
    @workflowMethod
    def ExtraStep(self) -> None: ...
    # ExtraStep is discovered and appended to inherited metadata
```
---
