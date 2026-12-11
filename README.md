# Todo MCP Server

A FastMCP-based todo server with a layered design:

- **Domain layer:** `src/todo_mcp_server/domain_layer/domain_models.py`
- **Service layer:** `src/todo_mcp_server/service_layer`
  - `JSONTodoListRepository` (JSON persistence with atomic writes)
  - `TodoListManager` (application service/orchestration)
- **Server layer:** `src/todo_mcp_server/server.py` (MCP tool handlers)

## Requirements

- Python `>=3.15`
- `uv`

## Setup

```bash
uv sync
```

## Run the MCP server

```bash
uv run todo-mcp-server
```

## Run with FastMCP Inspector

```bash
uv run fastmcp dev inspector src/todo_mcp_server/server.py:mcp --with-editable . --no-reload --ui-port 6384 --server-port 6385
```

By default, todos are persisted to:

`src/todo_mcp_server/service_layer/json/todos.json`

## Available MCP tools

- `create_todo(name, details, due_date)`
- `get_todo(todo_id)`
- `list_todos(status?, due_from?, due_to?, overdue_only?, reference_date?)`
- `update_todo_details(todo_id, details)`
- `update_todo_due_date(todo_id, due_date)`
- `start_todo(todo_id)`
- `complete_todo(todo_id)`
- `reopen_todo(todo_id)`
- `reset_todo(todo_id)`
- `remove_todo(todo_id)`

All tools return structured payloads shaped like:

- success: `{"ok": true, "data": ...}`
- error: `{"ok": false, "error": {"type": "...", "message": "..."}}`

## Validation

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest -q
```