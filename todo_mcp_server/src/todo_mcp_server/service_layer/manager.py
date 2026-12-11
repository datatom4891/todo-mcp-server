from __future__ import annotations

from datetime import date
from uuid import UUID

from todo_mcp_server.domain_layer.domain_models import TodoItem, TodoList, TodoStatus
from todo_mcp_server.service_layer.repository import JSONTodoListRepository


class TodoListManager:
    """Application service that orchestrates TodoList operations and persistence."""

    def __init__(self, repository: JSONTodoListRepository) -> None:
        self._repository = repository
        self._todo_list = self._repository.load()

    @property
    def todo_list(self) -> TodoList:
        """Expose the current in-memory TodoList instance."""
        return self._todo_list

    def reload(self) -> TodoList:
        """Reload and replace the in-memory TodoList from persistent storage."""
        self._todo_list = self._repository.load()
        return self._todo_list

    def create_todo(self, name: str, details: str, due_date: date) -> TodoItem:
        """Create a todo item and persist the updated list."""
        todo_item = self._todo_list.add_item(name=name, details=details, due_date=due_date)
        self._save()
        return todo_item

    def get_todo(self, todo_id: UUID) -> TodoItem:
        """Return a todo item by identifier."""
        return self._todo_list.get_item(todo_id)

    def remove_todo(self, todo_id: UUID) -> TodoItem:
        """Remove a todo item and persist the updated list."""
        removed = self._todo_list.remove_item(todo_id)
        self._save()
        return removed

    def update_todo_details(self, todo_id: UUID, details: str) -> TodoItem:
        """Update a todo item's details and persist the updated list."""
        todo_item = self._todo_list.update_item_detail(todo_id=todo_id, details=details)
        self._save()
        return todo_item

    def update_todo_due_date(self, todo_id: UUID, due_date: date) -> TodoItem:
        """Update a todo item's due date and persist the updated list."""
        todo_item = self._todo_list.update_item_due_date(todo_id=todo_id, new_due_date=due_date)
        self._save()
        return todo_item

    def start_todo(self, todo_id: UUID) -> TodoItem:
        """Move a todo from NOT_STARTED to ONGOING and persist the updated list."""
        todo_item = self._todo_list.get_item(todo_id)
        todo_item.start()
        self._save()
        return todo_item

    def complete_todo(self, todo_id: UUID) -> TodoItem:
        """Mark an ONGOING todo as COMPLETED and persist the updated list."""
        todo_item = self._todo_list.get_item(todo_id)
        todo_item.complete()
        self._save()
        return todo_item

    def reopen_todo(self, todo_id: UUID) -> TodoItem:
        """Reopen a COMPLETED todo and persist the updated list."""
        todo_item = self._todo_list.reopen_item(todo_id)
        self._save()
        return todo_item

    def reset_todo(self, todo_id: UUID) -> TodoItem:
        """Move an ONGOING todo back to NOT_STARTED and persist the updated list."""
        todo_item = self._todo_list.get_item(todo_id)
        todo_item.reset()
        self._save()
        return todo_item

    def list_todos(
        self,
        *,
        status: TodoStatus | None = None,
        due_from: date | None = None,
        due_to: date | None = None,
        overdue_only: bool = False,
        reference_date: date | None = None,
    ) -> list[TodoItem]:
        """List todo items with optional filters."""
        return self._todo_list.list_items(
            status=status,
            due_from=due_from,
            due_to=due_to,
            overdue_only=overdue_only,
            reference_date=reference_date,
        )

    def _save(self) -> None:
        """Persist the in-memory TodoList."""
        self._repository.save(self._todo_list)