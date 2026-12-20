# Testing and Verification Rules

This document governs automated test creation, execution, and test-result
records for eNuts.

## 1. Purpose

Tests provide executable evidence that implementation behavior satisfies
requirements and acceptance criteria.

Test descriptions alone are not verification.

## 2. Test Creation

When implementation introduces or changes observable behavior:

- Create or update automated tests where practical.
- Map tests to the relevant acceptance criteria.
- Include positive, negative, boundary, and failure cases as appropriate.
- Verify regression-sensitive behavior.
- Use isolated fixtures and temporary resources where possible.
- Avoid requiring physical devices or manual interaction when a reliable
  automated alternative exists.

Tests must verify behavior, not merely reproduce the implementation's
internal structure.

## 3. Acceptance Criteria Traceability

Each acceptance criterion should reference one or more tests when automated
verification is applicable.

Tests should identify the criteria they cover through names, comments,
markers, or a traceability section in the test documentation.

A test may cover multiple criteria. A criterion may require multiple tests.

Do not claim complete coverage merely because a test file exists.

## 4. Test Types

Use the most appropriate test level:

- Unit tests for isolated functions and components.
- Integration tests for interactions between modules and services.
- UI tests for observable interface behavior and event handling.
- Regression tests for previously corrected defects.
- End-to-end tests for complete workflows where the environment permits.

Prefer fast, deterministic tests at lower levels, supplemented by integration
and end-to-end coverage.

## 5. Test Environment

Document relevant requirements such as:

- Python and dependency versions.
- Operating system or platform.
- Required environment variables and configuration.
- External services.
- Hardware or device requirements.
- Required fixtures or test data.

Tests must not silently depend on a developer's personal environment.

## 6. Execution and Reporting

For every implementation task, record:

- Exact command executed.
- Test scope.
- Environment where relevant.
- Passed, failed, skipped, and blocked counts.
- Failure details.
- Tests not executed and why.
- Known limitations.

Never report an unexecuted test as passing.

A test result must represent an actual execution, not an expected outcome.

## 7. Infeasible Automation

If a criterion cannot be tested automatically:

- Explain why.
- Identify the manual or alternative verification method.
- Record the evidence required.
- Identify the remaining verification gap.
- Report the gap as a risk or blocker when appropriate.

Manual testing must not be used as a substitute when reliable automation is
reasonably practical.

## 8. Test Quality

Tests should be:

- Deterministic.
- Repeatable.
- Isolated where practical.
- Explicit about expected outcomes.
- Safe to execute repeatedly.
- Independent of unrelated test execution order.
- Clear about cleanup and resource ownership.

Do not weaken or remove an existing test merely to make an implementation
pass.

If a test is obsolete or incorrect, document the reason for changing it.

## 9. Test Results

Store reusable test-result records using the template in
`.project/templates/documentTemplates.md`.

Task-specific test results should be linked to the relevant instruction and
acceptance criteria.

Do not confuse test results with the acceptance criteria themselves.

## 10. Completion

The final implementation report must distinguish:

- Tests executed and passed.
- Tests executed and failed.
- Tests skipped.
- Tests not run.
- Tests blocked by environment or dependencies.
- Manual verification still required.

A successful test run does not automatically prove that every acceptance
criterion has been satisfied.