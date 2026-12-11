# Todo MCP Server Agent Guide

This repository contains a Python MCP todo server in `todo_mcp_server`, including domain models, service-layer persistence/orchestration, and FastMCP tool handlers.

## What exists today

- **Core domain model:** `todo_mcp_server/src/todo_mcp_server/domain_layer`
  - `TodoItem`: lifecycle (`NOT_STARTED` -> `ONGOING` -> `COMPLETED`) and due-date behavior.
  - `TodoList`: in-memory collection with add/get/remove/update/reopen/list operations.
- **Service layer:** `todo_mcp_server/src/todo_mcp_server/service_layer`
  - `JSONTodoListRepository`: JSON load/save with schema validation and atomic writes.
  - `TodoListManager`: application service over domain operations + persistence.
- **MCP server:** `todo_mcp_server/src/todo_mcp_server/server.py`
  - `create_server(...)` wires FastMCP tools to `TodoListManager`.
  - `todo_mcp_server.__init__.py:main()` starts the server via `mcp.run()`.
- **Domain errors:** `todo_mcp_server/src/todo_mcp_server/error_handling.py`
- **Tests:** `todo_mcp_server/tests` includes domain, repository, manager, and server tool tests.
- **Project metadata/deps:** `todo_mcp_server/pyproject.toml`

## Architecture

1. **Domain layer** (`domain_layer`): business rules and invariants.
2. **Service layer** (`service_layer`): repository + orchestration and save boundaries.
3. **Server layer** (`server.py`): FastMCP tool interface and response/error shaping.

## Working conventions observed

- Keep transition rules enforced in domain methods (do not duplicate checks in higher layers unless needed for input shape validation).
- Prefer typed Python (`mypy` is configured in dev deps).
- Tests are written with `pytest` and should be updated with behavior changes.
- Keep date and status logic explicit; avoid silent fallbacks.

## Local commands (run in `todo_mcp_server`)

- `uv run pytest`
- `uv run mypy src`
- `uv run ruff check .`
- `uv run fastmcp dev inspector src/todo_mcp_server/server.py:mcp --with-editable . --no-reload --ui-port 6384 --server-port 6385`

## Persistence/runtime notes

- A single `TodoList` instance is expected for now.
- Persistence backend is JSON (not pickle).
- Writes are atomic (temp file then replace).
