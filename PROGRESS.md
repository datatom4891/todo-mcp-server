# Progress Diary

## 2026-12-04

### Time not recorded
- Created `src/todo_mcp_server/domain_layer/domain_models.py`, including the `TodoItem` domain class.
- Requested test coverage for the `TodoItem` class and had tests written.

## 2026-12-05

### 10:11-10:23 CST
- Located the project under `todo_mcp_server`.
- Confirmed that `mypy` is listed as a dev dependency in `todo_mcp_server/pyproject.toml`.
- Ran mypy on the `src` folder with `uv run mypy src`.
- Found 2 mypy errors in `src/todo_mcp_server/domain_layer/domain_models.py`.
- Reviewed the errors and identified the following correction:
  - Add an explicit nullable type (`date | None`) to `completion_date`.
  - Guard `completion_date` before subtracting it from a date in `overdue_days()`.

### 12:33 CST
- Added class docstrings to `TodoStatus` and `TodoItem` in `domain_models.py`.

### 12:37 CST
- Added docstrings to all methods of the `TodoItem` class.

### 21:50-23:49 CST
- Reviewed `TodoList.update_item()` and proposed a direct, multi-field update approach.
- Reviewed and updated the transition from `COMPLETED` to `NOT_STARTED` by introducing a dedicated `reset()` operation.
- Completed a full review of `domain_models.py` covering runtime behavior, API consistency, typing, and state transitions.
- Simplified overdue logic so only unfinished items are considered currently overdue.
- Identified and fixed the missing return behavior in `remove_item()`.
- Corrected duplicate-name detection to compare normalized name hashes.
- Replaced `typing.List` with the built-in `list` annotation and copied incoming lists in `TodoList`.
- Discussed and implemented exception-based error handling for:
  - Missing todo items.
  - Duplicate todo names.
  - Invalid state transitions.
- Corrected the exception import path, unreachable `None` checks, and return type annotations.
- Tightened `TodoItem` transitions so `start()`, `complete()`, `reopen()`, and `reset()` enforce valid lifecycle changes.
- Added class and exception docstrings.
- Ran `mypy`, `ruff`, and `pytest` repeatedly during the review.

### 23:50 CST
- Reviewed the completed exception-based implementation and confirmed `mypy` passes.
- Identified remaining test and lint work, including transition tests that did not match the new lifecycle rules.

## 2026-12-06

### 00:08-00:14 CST
- Updated transition tests to use the enforced lifecycle: `NOT_STARTED` to `ONGOING` to `COMPLETED`.
- Added tests for successful reopening and resetting.
- Added tests verifying that invalid `start()`, `complete()`, `reopen()`, and `reset()` transitions raise `InvalidTodoTransitionError`.
- Updated the completed-item overdue-day test description and expectation.
- Verified that all 20 tests pass and `mypy` reports no issues.
- Confirmed the remaining issues are six Ruff lint fixes, and documented how to apply and verify them with `ruff check --fix`.

### 00:28 CST
- Fixed `TodoList.list_items()` to support reference-date-based overdue filtering.
- Updated `TodoItem.is_overdue()` and `overdue_days()` to accept an optional reference date.
- Added tests for combined filters, inclusive date boundaries, sorting, invalid ranges, and reference-date calculations.
- Verified `ruff` and `mypy` pass and all 24 tests pass.

### 09:58 CST
- Reviewed the status guard in `TodoItem.update_details()`.
- Changed the method to explicitly allow only `NOT_STARTED` and `ONGOING` items.
- Removed duplicate validation from `TodoList.update_item_detail()` so transition rules remain centralized in `TodoItem`.
- Added tests for both editable statuses and for preserving details when a completed item is updated.

## 2026-12-10

### 18:17-20:56 CST
- Added root-level agent guidance files:
  - `AGENT.md` with current architecture, conventions, and local validation commands.
  - `CLAUDE.md` instructing Claude agents to use `AGENT.md` as the primary readme.
- Confirmed and documented architecture decisions:
  - Use JSON persistence (not pickle) for a single `TodoList`.
  - Introduce a service layer (`TodoListManager`) between MCP handlers and domain models.
- Implemented `JSONTodoListRepository` in `src/todo_mcp_server/service_layer/repository.py`:
  - Added `load()`/`save()` for `TodoList`.
  - Added TodoList/TodoItem serialization and deserialization helpers.
  - Added schema version checks and payload validation.
  - Added atomic file persistence via temp-file write + `os.replace`.
  - Verified with `uv run mypy src` and `uv run pytest -q` (26 tests passing at that point).
- Updated module rename references from `models` to `domain_layer` in docs where needed:
  - Corrected remaining path references in `PROGRESS.md`.
  - Confirmed tests already imported from `todo_mcp_server.domain_layer.domain_models`.
- Implemented `TodoListManager` in `src/todo_mcp_server/service_layer/manager.py`:
  - Loads persisted state on initialization.
  - Orchestrates CRUD/lifecycle operations (`create`, `get`, `remove`, `update`, `start`, `complete`, `reopen`, `reset`, `list`, `reload`).
  - Persists after each mutating operation via `_save()`.
  - Verified with `uv run mypy src` and `uv run pytest -q` (26 tests passing at that point).
- Added service-layer unit tests:
  - `tests/test_repository.py` for repository load/save roundtrip and error handling.
  - `tests/test_manager.py` for manager orchestration, persistence calls, transitions, and reload behavior.
  - Ran full suite with `uv run pytest -q`: **36 passed**.

### 20:58-21:01 CST
- Implemented MCP server layer in `src/todo_mcp_server/server.py` with FastMCP tools wired to `TodoListManager`.
- Added tool handlers for create/get/list/update/remove and lifecycle transitions (`start`, `complete`, `reopen`, `reset`).
- Added server response shaping with explicit success/error payloads and serialized todo output.
- Updated package entrypoint (`src/todo_mcp_server/__init__.py`) so `main()` starts the MCP server via `mcp.run()`.
- Added server unit tests in `tests/test_server.py` covering:
  - create/get flow,
  - lifecycle + list filtering,
  - duplicate creation errors,
  - invalid transition errors,
  - missing-item errors.
- Re-ran validation:
  - `uv run mypy src tests` (passes),
  - `uv run pytest -q` (**41 passed**).
