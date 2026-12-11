from __future__ import annotations

from datetime import date
from pathlib import Path
from uuid import UUID

from fastmcp import FastMCP

from todo_mcp_server.domain_layer.domain_models import TodoItem, TodoStatus
from todo_mcp_server.error_handling import (
    DuplicateTodoError,
    InvalidDateRangeError,
    InvalidTodoTransitionError,
    TodoNotFoundError,
)
from todo_mcp_server.service_layer.manager import TodoListManager
from todo_mcp_server.service_layer.repository import JSONTodoListRepository


def _serialize_todo_item(todo_item: TodoItem) -> dict[str, object]:
    return {
        "todo_id": str(todo_item.todo_id),
        "name": todo_item.name,
        "details": todo_item.details,
        "status": todo_item.status.value,
        "due_date": todo_item.due_date.isoformat(),
        "completion_date": todo_item.completion_date.isoformat() if todo_item.completion_date is not None else None,
    }


def _success(data: object = None) -> dict[str, object]:
    return {"ok": True, "data": data}


def _error(exc: Exception) -> dict[str, object]:
    return {
        "ok": False,
        "error": {
            "type": exc.__class__.__name__,
            "message": str(exc),
        },
    }


def _default_repository_path() -> Path:
    return Path(__file__).resolve().parent / "service_layer" / "json" / "todos.json"


def create_server(
    *,
    manager: TodoListManager | None = None,
    repository_path: str | Path | None = None,
) -> FastMCP:
    active_manager = manager
    if active_manager is None:
        path = Path(repository_path) if repository_path is not None else _default_repository_path()
        repository = JSONTodoListRepository(path)
        active_manager = TodoListManager(repository=repository)

    mcp = FastMCP(
        name="Todo MCP Server",
        instructions="Manage todos using create, update, transition, and listing tools.",
    )

    @mcp.tool()
    def create_todo(name: str, details: str, due_date: date) -> dict[str, object]:
        try:
            todo_item = active_manager.create_todo(name=name, details=details, due_date=due_date)
            return _success(_serialize_todo_item(todo_item))
        except (DuplicateTodoError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def get_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.get_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def list_todos(
        status: TodoStatus | None = None,
        due_from: date | None = None,
        due_to: date | None = None,
        overdue_only: bool = False,
        reference_date: date | None = None,
    ) -> dict[str, object]:
        try:
            items = active_manager.list_todos(
                status=status,
                due_from=due_from,
                due_to=due_to,
                overdue_only=overdue_only,
                reference_date=reference_date,
            )
            return _success([_serialize_todo_item(item) for item in items])
        except (InvalidDateRangeError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def update_todo_details(todo_id: UUID, details: str) -> dict[str, object]:
        try:
            todo_item = active_manager.update_todo_details(todo_id=todo_id, details=details)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def update_todo_due_date(todo_id: UUID, due_date: date) -> dict[str, object]:
        try:
            todo_item = active_manager.update_todo_due_date(todo_id=todo_id, due_date=due_date)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def start_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.start_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def complete_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.complete_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def reopen_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.reopen_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def reset_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.reset_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, InvalidTodoTransitionError, RuntimeError, ValueError) as exc:
            return _error(exc)

    @mcp.tool()
    def remove_todo(todo_id: UUID) -> dict[str, object]:
        try:
            todo_item = active_manager.remove_todo(todo_id=todo_id)
            return _success(_serialize_todo_item(todo_item))
        except (TodoNotFoundError, RuntimeError, ValueError) as exc:
            return _error(exc)

    return mcp


mcp = create_server()
