# ==================================================================================
from __future__ import annotations

# ==================================================================================
from collections.abc import Callable
from functools import wraps
from inspect import isawaitable, iscoroutinefunction
from typing import TypeVar, overload

# ==================================================================================
from utilities import createTask, getRunningLoop

# ==================================================================================
_T = TypeVar("_T", bound=type)
_SYNC_WF_PREFIX = "_w"
_ASYNC_WF_PREFIX = "_a"

_WORKFLOW_METHOD = "__jagfx_workflow_method__"
_WORKFLOW_METHOD_ASYNC = "__jagfx_workflow_method_async__"
_WORKFLOW_METADATA = "__jagfx_workflow__"
_WORKFLOW_ASYNC = "__jagfx_workflow_async__"
_WORKFLOW_GUARD = "__jagfx_workflow_active__"
_WORKFLOW_INIT_WRAPPED = "__jagfx_workflow_init_wrapped__"
_WORKFLOW_SUBCLASS_WRAPPED = "__jagfx_workflow_subclass_wrapped__"


# ==================================================================================
def _normalize_workflow_name(name: str) -> str:
    """Validate and return an explicit workflow method name as-is.

    Legacy ``_w`` / ``_a`` prefixes are still accepted for unmigrated code, but
    new workflow methods should use bare names identified by ``@workflowMethod``.
    """
    if not name:
        raise ValueError("Workflow name must be a non-empty string.")

    if name in (_SYNC_WF_PREFIX, _ASYNC_WF_PREFIX):
        raise ValueError(
            f"Workflow name {name!r} must include a name after the prefix."
        )

    return name


# ==================================================================================
# ==================================================================================
def _get_workflow_function(value):
    """Return the underlying function for a method or method descriptor."""
    return value.__func__ if isinstance(value, (staticmethod, classmethod)) else value


# ==================================================================================
def workflowMethod(method=None, *, async_: bool = False):
    """Mark a method for automatic workflow execution.

    Regular methods remain synchronous unless async_=True. Native async
    methods are always scheduled and awaited, regardless of this option.
    """

    def decorate(target):
        function = _get_workflow_function(target)
        if not callable(function):
            raise TypeError("workflowMethod can only decorate callable methods.")

        setattr(function, _WORKFLOW_METHOD, True)
        setattr(function, _WORKFLOW_METHOD_ASYNC, async_)
        return target

    if method is None:
        return decorate

    return decorate(method)


# ==================================================================================
def _discover_workflows(cls: type) -> tuple[str, ...]:
    """Discover decorated methods and legacy prefixed methods."""
    return tuple(
        name
        for name, value in cls.__dict__.items()
        if (
            callable(_get_workflow_function(value))
            and (
                getattr(_get_workflow_function(value), _WORKFLOW_METHOD, False) or 
                name.startswith((_SYNC_WF_PREFIX, _ASYNC_WF_PREFIX))
            )
        )
    )


# ==================================================================================
def _run_workflow(instance: object) -> None:
    names = getattr(type(instance), _WORKFLOW_METADATA, None)
    preferAsync: bool = getattr(type(instance), _WORKFLOW_ASYNC, True)

    if not names:
        return

    for name in names:
        method = getattr(instance, name, None)
        if not callable(method):
            raise TypeError(
                f"Workflow method {name!r} was not found on {type(instance).__name__}."
            )

        function = _get_workflow_function(method)
        isNativeAsync = iscoroutinefunction(method) or iscoroutinefunction(function)
        isDecorated = getattr(function, _WORKFLOW_METHOD, False)
        methodAsync = getattr(function, _WORKFLOW_METHOD_ASYNC, False)

        # Native async methods always run asynchronously. Decorated regular methods
        # use their method-level option; legacy _a methods use the class-level option.
        shouldSchedule = (
            isNativeAsync
            or (isDecorated and methodAsync)
            or (not isDecorated and name.startswith(_ASYNC_WF_PREFIX) and preferAsync)
        )

        if not shouldSchedule:
            method()
            continue

        loop = getRunningLoop()
        if loop is None:
            if isNativeAsync:
                raise RuntimeError(
                    f"Native async workflow method {name!r} requires a running event loop."
                )

            # Preserve legacy behavior for synchronous methods when no loop exists.
            method()
            continue

        async def _runner(workflowMethod=method):
            result = workflowMethod()
            if isawaitable(result):
                await result

        createTask(_runner)

# ==================================================================================
def _wrap_init(cls: type, original_init: Callable) -> None:
    if getattr(original_init, _WORKFLOW_INIT_WRAPPED, False):
        return

    @wraps(original_init)
    def wrapped_init(self, *init_args, **init_kwargs):
        outermost = not getattr(self, _WORKFLOW_GUARD, False)
        if outermost:
            setattr(self, _WORKFLOW_GUARD, True)

        try:
            original_init(self, *init_args, **init_kwargs)

        except BaseException:
            if outermost: delattr(self, _WORKFLOW_GUARD)
            raise

        if outermost:
            try:
                _run_workflow(self)

            finally:
                delattr(self, _WORKFLOW_GUARD)

    setattr(wrapped_init, _WORKFLOW_INIT_WRAPPED, True)
    cls.__init__ = wrapped_init


# ==================================================================================
def _prepare_subclass(cls: type) -> None:
    """Install the workflow construction boundary on a new subclass."""

    original_init = cls.__dict__.get("__init__")

    if original_init is None:

        def generated_init(self, *init_args, **init_kwargs):
            super(cls, self).__init__(*init_args, **init_kwargs)

        _wrap_init(cls, generated_init)
    else:
        _wrap_init(cls, original_init)

    original_hook = cls.__dict__.get("__init_subclass__")
    if original_hook is None:
        return

    if isinstance(original_hook, classmethod):
        original_hook_function = original_hook.__func__
    else:
        original_hook_function = original_hook

    if getattr(original_hook_function, _WORKFLOW_SUBCLASS_WRAPPED, False):
        return

    @wraps(original_hook_function)
    def wrapped_hook(subclass, **kwargs):
        original_hook_function(subclass, **kwargs)
        _prepare_subclass(subclass)

    setattr(wrapped_hook, _WORKFLOW_SUBCLASS_WRAPPED, True)
    cls.__init_subclass__ = classmethod(wrapped_hook)


# ==================================================================================
def _install_subclass_hook(cls: type) -> None:
    """Install propagation for a workflow root that has no inherited hook."""

    original_hook = cls.__dict__.get("__init_subclass__")

    if original_hook is not None:
        if isinstance(original_hook, classmethod):
            original_hook_function = original_hook.__func__
        else:
            original_hook_function = original_hook

        if getattr(original_hook_function, _WORKFLOW_SUBCLASS_WRAPPED, False):
            return

        @wraps(original_hook_function)
        def wrapped_hook(subclass, **kwargs):
            original_hook_function(subclass, **kwargs)
            _prepare_subclass(subclass)
    else:

        @wraps(object.__init_subclass__)
        def wrapped_hook(subclass, **kwargs):
            super(cls, subclass).__init_subclass__(**kwargs)
            _prepare_subclass(subclass)

    setattr(wrapped_hook, _WORKFLOW_SUBCLASS_WRAPPED, True)
    cls.__init_subclass__ = classmethod(wrapped_hook)


# ==================================================================================
@overload
def workflow(cls: _T) -> _T: ...


@overload
def workflow(*names: str, async_: bool = True) -> Callable[[_T], _T]: ...


# ==================================================================================
def workflow(*args, async_: bool = True):
    """
    Decorate a class with an automatic post-construction workflow.

    Preferred identification uses the method-level ``@workflowMethod`` decorator.
    ``@workflow`` discovers methods defined directly on the decorated class that
    are marked with ``@workflowMethod`` (or, for legacy unmigrated code, whose
    names start with ``_w`` / ``_a``). Explicit names via
    ``@workflow("InitializeUI", "LoadState")`` define execution order and are
    used as-is (matching the actual method names).

    Execution rules for each discovered/listed method:

    - Methods marked ``@workflowMethod`` run synchronously unless
      ``async_=True`` is set on the method decorator, or the method is a native
      ``async def`` (native async is always scheduled).
    - Legacy ``_w...`` names run synchronously; legacy ``_a...`` names follow
      the class-level ``async_`` flag when no method decorator is present.

    Workflow metadata is inherited normally by subclasses; a subclass decorated
    with ``@workflow`` replaces that metadata rather than merging with its base
    class.

    The construction boundary is propagated through ``__init_subclass__`` so a
    subclass workflow runs only after that subclass's own ``__init__`` returns.
    The QObject metaclass is therefore left untouched.
    """

    if len(args) == 1 and isinstance(args[0], type):
        cls = args[0]
        names: tuple[str, ...] | None = None

    elif not args:
        cls = None
        names = None

    else:
        if not all(isinstance(name, str) for name in args):
            raise TypeError("Workflow names must be strings.")

        names = tuple(_normalize_workflow_name(name) for name in args)
        if len(names) != len(set(names)):
            raise ValueError("Workflow names must be unique.")
        cls = None

    def decorate(target: _T) -> _T:
        workflow_names = names if names is not None else _discover_workflows(target)
        setattr(target, _WORKFLOW_METADATA, workflow_names)
        setattr(target, _WORKFLOW_ASYNC, async_)

        if "__init_subclass__" not in target.__dict__:
            _install_subclass_hook(target)

        else:
            _prepare_subclass(target)

        if "__init__" in target.__dict__:
            _wrap_init(target, target.__dict__["__init__"])

        else:

            def generated_init(self, *init_args, **init_kwargs):
                super(target, self).__init__(*init_args, **init_kwargs)

            _wrap_init(target, generated_init)

        return target

    if cls is not None:
        return decorate(cls)

    return decorate
