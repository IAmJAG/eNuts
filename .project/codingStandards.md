# eNuts Coding Standards

This document defines the naming conventions and coding style used throughout the eNuts project codebase. It is the single source of truth for both naming and coding style.

The conventions in this document are based on the existing repository standards. Where older or uploaded guidelines conflict with the repository's established conventions, this document follows the repository version.

---

# Part I — Naming Conventions

## 1. General Rules

All new code and modified code must follow these naming conventions unless an explicitly documented exemption applies.

### 1.1 Modules

Use dunder followed by lowercase for module filenames.

Examples:
- `__videocache.py`
- `__framecache.py`

This is unconventional for standard Python modules, but is an established eNuts convention.

### 1.2 Classes

**Regular/public classes:** use PascalCase.

Examples:
- `VideoCache`
- `FrameCache`
- `CacheConfig`

**Internal/private classes:** use camelCase.

Examples:
- `videoCache`
- `frameCache`
- `cacheConfig`

### 1.3 Functions

**Public functions:** use camelCase.

Examples:
- `getFrame()`
- `putFrame()`
- `clearCache()`

**Private functions:** prefix with `_`, followed by camelCase.

Examples:
- `_getFrame()`
- `_putFrame()`
- `_clearCache()`

### 1.4 Constants and Global Variables

**Module-level constants:** use UPPERCASE with the `C_` prefix.

Examples:
- `C_MAX_FRAMES`
- `C_DEFAULT_CACHE_SIZE`

**Global variables:** use UPPERCASE with the `G_` prefix.

Examples:
- `G_GLOBAL_CONFIG`
- `G_APP_INSTANCE`

Avoid global variables where dependency injection or explicit ownership is practical.

### 1.5 Variables

**Local variables:** use camelCase.

Examples:
- `localVariable`
- `frameData`
- `cacheSize`

**Non-instance variables at module or wider scope:** prefix with `nl`, followed by TitleCase.

Examples:
- `nlTotalFrames`
- `nlFrameCount`

**Class variables shared by instances:** use UPPERCASE.

Examples:
- `DEFAULT_MAX_FRAMES`
- `CACHE_ENABLED`

Do not add a `CL_` prefix; the repository convention does not use it.

### 1.6 Instance Variables and Attributes

**Private instance variables:** prefix with `_`, followed by camelCase.

Examples:
- `_cache`
- `_config`
- `_currentPosition`
- `_maxFrames`

**Private class attributes:** use the same `_camelCase` convention.

### 1.7 Function Arguments

Use camelCase.

Examples:
- `frameId`
- `cacheConfig`
- `position`

### 1.8 Public Properties and Accessors

Use camelCase for public properties and accessors.

This applies whether or not the class inherits an attribute with the same name.

Examples:
- `maxFrames`
- `enabled`
- `currentPosition`
- `text`
- `icon`

When a property overlaps with an inherited attribute, account for the parent class's behavior and contract. Do not change the naming convention to TitleCase to resolve the overlap.

### 1.9 Enum Classes

Prefix enum class names with `e`, followed by TitleCase.

Examples:
- `eAlignment`
- `eSideBarState`

## 2. Naming Exemptions

The following cases are authorized exceptions:

- **Testing and validation:** test files and validation code may use names appropriate to the test framework and test purpose.
- **Authorized existing class names:** classes such as `ENutsConfiguration`, `dataFormPage`, `logViewer`, `cardBase`, `eStyleColorProperties`, and `iComponent` are recognized exceptions.
- **Qt overrides:** overridden Qt methods may retain the exact API spelling, including `setupUI`, `mousePressEvent`, and `paintEvent`.
- **Logger functions:** logger APIs such as `debug`, `info`, and `error` retain lowercase names for API compatibility.
- **Entry points:** standard entry points such as `main` retain lowercase naming.

An exemption should not be generalized to unrelated new code.

---

# Part II — Coding Style

## 3. Imports

- Group imports using the repository's section separator:

  `# ====================================================================================================`

- Order import groups as follows:
  1. Standard library
  2. Third-party libraries, including PySide6
  3. Local project modules

- Separate the groups with the section separator.
- Follow the established import grouping in the surrounding module.

Import grouping is used in most files and should be followed for all new code.

## 4. Code Structure and Design

- Use object-oriented design where it fits the responsibility and lifecycle of the component.
- Apply inheritance, decorators, and established design patterns appropriately.
- Prefer dependency injection for dependencies and shared services.
- Use properties to encapsulate class attributes.
- Use interfaces/contracts and protocols to preserve modularity.
- Most classes should have corresponding contracts or protocols, especially where circular references are likely.
- Keep responsibilities explicit and avoid unnecessary coupling.

Established design patterns include:
- Dependency Injection
- Singleton
- Factory
- Transient and other appropriate dependency lifecycles

Use a pattern because it addresses a real design requirement, not merely to increase abstraction.

## 5. Decorators and Overloading

Use existing project decorators and dispatch mechanisms where they are appropriate to the code being written.

Examples include:
- `@processMarker(True, True)`
- `@OverloadDispatcher`
- `@benchmark`

Use the project's established decorator and overload conventions rather than introducing a separate implementation for an existing capability.

Benchmark only performance-sensitive code where measurement is useful.

## 6. Type Hints

- Use type hints extensively for function parameters and return values.
- Annotate variables where doing so improves clarity or is needed for accurate typing.
- Keep annotations accurate and synchronized with actual behavior.
- Use the project's interfaces and protocols to express contracts between modules.

## 7. Error Handling and Logging

- Use `try-except` blocks with specific exception types.
- Avoid broad exception handling unless there is a deliberate boundary-level reason.
- Log errors using the project's custom logger.
- Use appropriate severity levels, including warning, error, critical, and fatal.
- Log important milestones with debug and verbose logging where appropriate.
- Do not silently swallow errors that affect correctness, state, or lifecycle.
- Handle platform-specific behavior explicitly, such as Windows-specific calls.

## 8. Indentation and Spacing

- Use four spaces for indentation.
- Maintain consistent spacing around operators.
- Include appropriate spacing after commas.
- Follow the formatting conventions of the surrounding code.

## 9. Comments and Docstrings

- Prefer self-documenting code and keep comments minimal.
- Add docstrings to decorators and key functions where their behavior or contract is not immediately clear.
- Use section separators to organize logical code blocks.
- Do not include the `LOGS` directory in project documentation structures.

Comments should explain intent, constraints, or non-obvious decisions rather than restating the code.

## 10. Constants and Variables

- Follow the naming prefixes and scope conventions in Part I.
- Avoid unnecessary global state.
- Prefer dependency injection and explicit ownership over shared mutable globals.
- Keep variable scope as narrow as practical.

## 11. GUI and Framework Usage

- Use PySide6 (Qt) for UI components with the project's custom jAGQt wrappers.
- Implement layouts, events, and icons consistently with existing components.
- Follow established Qt object and widget lifecycle practices.
- Process QSS (Qt Style Sheets) variables and placeholders using the project's established regex-based handling.

### 11.1 Signals and Threading

When working with Signal classes, identify whether the signal is a PySide6 Signal or a jAGFx Signal.

These signal implementations have different threading behavior and cross-thread communication capabilities. Do not assume they are interchangeable.

Consider:
- Which thread emits the signal
- Which thread receives it
- Whether cross-thread delivery is required
- Whether the selected signal implementation supports the required behavior

## 12. Configuration

- Load application configuration from JSON files using established project configuration mechanisms.
- Keep configuration access consistent with existing configuration services.
- Validate configuration values at appropriate boundaries.
- Avoid introducing independent configuration-loading mechanisms when an existing project service already owns that responsibility.

## 13. Cross-Platform Compatibility

- Preserve cross-platform compatibility where applicable.
- Isolate platform-specific operations.
- Handle platform-specific exceptions and behavior explicitly.
- Do not assume a platform-specific API is available on every supported system.

## 14. Enforcement

- All new code must follow these standards.
- Modified code should follow the same standards when it is practical to update it without expanding the scope unnecessarily.
- Code reviews should check naming, imports, typing, contracts, lifecycle, and error handling.
- Automated tools may be used to validate compliance as the project's tooling evolves.

## 15. Rationale

These standards promote:

- **Consistency:** uniform conventions across the codebase.
- **Readability:** clear distinctions between classes, functions, variables, and scope.
- **Maintainability:** predictable code organization and easier modification.
- **Modularity:** explicit contracts and controlled dependencies.
- **Reliability:** accurate typing, deliberate error handling, and lifecycle management.
- **Compatibility:** consistent integration with the project's GUI and framework components.