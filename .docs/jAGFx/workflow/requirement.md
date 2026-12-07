# Requirements & Design Specifications

## 1. Project Overview
Provide a lightweight, decorator-driven post-construction workflow for UI and service classes so initialization steps run automatically after `__init__` without custom metaclasses (compatible with Qt/`QObject`).

## 2. Functional Requirements
- **FR-1:** `@workflowMethod` marks instance methods for automatic execution after construction.
- **FR-2:** `@workflow` on a class installs an `__init__` boundary that runs discovered or explicitly listed workflow methods once the outermost `__init__` returns.
- **FR-3 (Discover mode):** When no names are passed to `@workflow`, discovery must recognize all `@workflowMethod` (and legacy `_w`/`_a`) methods on the decorated class **and** along its MRO, including methods defined on subclasses when discovery or subclass preparation applies to them.
- **FR-4:** Explicit `@workflow("A", "B")` defines ordered names and replaces any inherited metadata on that class.
- **FR-5:** Undecorated subclasses of a `@workflow` root that define additional `@workflowMethod` methods must have those methods included in the subclass's effective metadata so they run after the subclass `__init__`.
- **FR-6:** Native `async def` workflow methods are always scheduled on the running event loop; decorated sync methods follow the method-level `async_` flag; legacy `_a` names follow the class-level `async_` flag.
- **FR-7:** Construction boundary propagates via `__init_subclass__` without replacing QObject metaclasses.

## 3. Non-Functional Requirements
- **NFR-1:** Discovery must be deterministic and free of duplicate names when methods are overridden.
- **NFR-2:** No import-time dependency on Qt beyond what the host process already loads.

## 4. Design Decisions & Standards Deviations

### Issue / Item 1: `MRO-wide discovery instead of cls.__dict__ only`
- **Affected Modules:** `src/jAGFx/workflow/__workflow.py`
- **Description of Standard / Best Practice:** Many decorator systems only inspect the class body (`cls.__dict__`) at decoration time.
- **Divergence:** `_discover_workflows` walks `cls.__mro__` so inherited and subclass-defined workflow methods are visible in discover mode.
- **Design Decision & Justification:** Subclasses commonly override or extend initialization steps (`InitializeUI`, extra steps). Limiting discovery to the decorated class body left subclass methods unrecognized unless the subclass re-applied `@workflow` with an explicit name list.
- **Code Doc Cross-Reference:** See `_discover_workflows` and `_prepare_subclass` in `workflow.md` / `implementation.md`.
