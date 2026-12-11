import hashlib
import uuid
from datetime import date
from enum import StrEnum, auto
from uuid import UUID

from todo_mcp_server.error_handling import (
    DuplicateTodoError,
    InvalidDateRangeError,
    InvalidTodoTransitionError,
    TodoNotFoundError,
)


class TodoStatus(StrEnum):
    """Statuses that represent the lifecycle of a todo item."""

    NOT_STARTED = auto()
    ONGOING = auto()
    COMPLETED = auto()

class TodoItem:
    """Represent a todo item and its status, schedule, and completion state."""

    def __init__(self, name: str, details:str, due_date:date) -> None:
        """Initialize a todo item with a unique identifier and initial status."""
        self.name: str = name
        self.name_hash = hashlib.sha256(name.lower().encode()).hexdigest()
        self.details: str = details
        self.status: TodoStatus = TodoStatus.NOT_STARTED
        self.due_date: date = due_date
        self.completion_date: date | None = None
        self.todo_id: UUID = uuid.uuid4()

    def update_details(self, details:str) -> None:
        """Replace details while the todo item is not started or ongoing."""
        if self.status not in (TodoStatus.NOT_STARTED, TodoStatus.ONGOING):
            raise InvalidTodoTransitionError("You cannot change the details of a completed todo item")
        self.details = details

    def start(self) -> None:
        """Change the status of a todo item from NOT_STARTED to ONGOING."""
        if self.status == TodoStatus.NOT_STARTED:
            self.status = TodoStatus.ONGOING
        else:
            raise InvalidTodoTransitionError("The item has already been started or completed")

    def reopen(self) -> None:
        """Reopen a completed todo item by setting its status to ongoing and clearing its completion date."""
        if self.status == TodoStatus.COMPLETED:
            self.status = TodoStatus.ONGOING
            self.completion_date = None
        else:
            raise InvalidTodoTransitionError("The item has not been completed, therefore it cannot be reopened")

    def reset(self) -> None:
        """Move an ongoing todo item back to not started."""
        if self.status == TodoStatus.ONGOING:
            self.status = TodoStatus.NOT_STARTED
            self.completion_date = None
        else:
            raise InvalidTodoTransitionError("The item has either been completed or not started, therefore it cannot be reset to not_started")

    def complete(self) -> None:
        """
           Mark the todo item as completed today.
           Items that haven't been started cannot be marked as completed.
        """
        if self.status == TodoStatus.ONGOING:
            self.status = TodoStatus.COMPLETED
            self.completion_date = date.today()
        else:
            raise InvalidTodoTransitionError("The item is currently not ongoing, therefore it cannot be completed")

    def change_due_date(self, new_due_date:date) -> None:
        """Set a new due date for the todo item."""
        self.due_date = new_due_date

    def is_overdue(self, reference_date: date | None = None) -> bool:
        """Return whether an unfinished todo is past its due date."""
        check_date = reference_date if reference_date is not None else date.today()
        return self.status != TodoStatus.COMPLETED and check_date > self.due_date

    def overdue_days(self, reference_date: date | None = None) -> int:
        """Return the number of overdue days relative to the reference date."""
        check_date = reference_date if reference_date is not None else date.today()

        if self.is_overdue(reference_date=check_date):
            return (check_date - self.due_date).days
        else:
            return 0

class TodoList:
    """
    Holds a list of TodoItems
    """
    def __init__(self, todo_items: list[TodoItem]) -> None:
        self.todo_items: list[TodoItem] = todo_items.copy()

    def add_item(self, name: str, details: str, due_date: date) -> TodoItem:
        """
        Adds a new todo item to the todo_items list after checking for duplicates
        """
        name_hash = hashlib.sha256(name.lower().encode()).hexdigest()
        for item in self.todo_items:
            if item.name_hash == name_hash:
                raise DuplicateTodoError(f"Todo Item {name} already exists")
        item = TodoItem(name, details, due_date)
        self.todo_items.append(item)
        return item

    def get_item(self, todo_id: UUID) -> TodoItem:
        for item in self.todo_items:
            if item.todo_id == todo_id:
                return item
        raise TodoNotFoundError(f"Todo Item with ID: {todo_id} not found")

    def remove_item(self, todo_id: UUID) -> TodoItem:
        item = self.get_item(todo_id)
        self.todo_items.remove(item)
        return item

    def update_item_detail(self, todo_id: UUID, details: str) -> TodoItem:
        """Update the details field of a todo item identified by its ID."""
        todo_item = self.get_item(todo_id)
        todo_item.update_details(details)
        return todo_item

    def update_item_due_date(self, todo_id: UUID, new_due_date: date) -> TodoItem:
        """
        Update the due date of a todo item identified by its ID,
        that has a status of NOT_STARTED or ONGOING.
        """
        todo_item = self.get_item(todo_id)

        if todo_item.status == TodoStatus.COMPLETED:
            raise InvalidTodoTransitionError("You cannot change the due date of a completed item")

        todo_item.change_due_date(new_due_date)
        return todo_item


    def reopen_item(self, todo_id: UUID) -> TodoItem:
        """
        Reopen a completed todo item
        """
        todo_item = self.get_item(todo_id)
        todo_item.reopen()
        return todo_item

    def list_items(
            self,
            *,
            status: TodoStatus | None = None,
            due_from: date | None = None,
            due_to: date | None = None,
            overdue_only: bool = False,
            reference_date: date | None = None,
    ) -> list[TodoItem]:
        """Return items matching the supplied filters, ordered by due date and name."""
        if due_from is not None and due_to is not None and due_from > due_to:
            raise InvalidDateRangeError(
                f"due_from ({due_from.isoformat()}) cannot be after due_to ({due_to.isoformat()})."
            )

        check_date = reference_date if reference_date is not None else date.today()
        results: list[TodoItem] = []

        for item in self.todo_items:
            if status is not None and item.status != status:
                continue
            if due_from is not None and item.due_date < due_from:
                continue
            if due_to is not None and item.due_date > due_to:
                continue
            if overdue_only and not item.is_overdue(reference_date=check_date):
                continue

            results.append(item)

        return sorted(results, key=lambda item: (item.due_date, item.name.lower()))
