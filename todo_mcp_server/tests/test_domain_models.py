from datetime import date, timedelta
from uuid import UUID

import pytest

from todo_mcp_server.domain_layer.domain_models import TodoItem, TodoList, TodoStatus
from todo_mcp_server.error_handling import (
    InvalidDateRangeError,
    InvalidTodoTransitionError,
)


def test_initializes_todo_item_with_default_values():
    # Verifies that construction stores the provided fields and initializes status, completion date, and UUID defaults.
    due_date = date.today() + timedelta(days=7)

    todo = TodoItem("Write tests", "Add unit coverage", due_date)

    assert todo.name == "Write tests"
    assert todo.details == "Add unit coverage"
    assert todo.status == TodoStatus.NOT_STARTED
    assert todo.due_date == due_date
    assert todo.completion_date is None
    assert isinstance(todo.todo_id, UUID)


@pytest.mark.parametrize("status", [TodoStatus.NOT_STARTED, TodoStatus.ONGOING])
def test_update_details_changes_details_for_editable_statuses(status):
    todo = TodoItem("Write tests", "Initial details", date.today())
    todo.status = status

    todo.update_details("Updated details")

    assert todo.details == "Updated details"


def test_update_details_rejects_completed_item_without_changing_details():
    todo = TodoItem("Write tests", "Initial details", date.today())
    todo.start()
    todo.complete()

    with pytest.raises(InvalidTodoTransitionError):
        todo.update_details("Updated details")

    assert todo.details == "Initial details"


def test_start_sets_status_to_ongoing():
    # Verifies that starting a not-started todo changes its status to ongoing.
    todo = TodoItem("Write tests", "Add unit coverage", date.today())

    todo.start()

    assert todo.status == TodoStatus.ONGOING


def test_reopen_sets_status_to_ongoing():
    # Verifies that reopening a completed todo changes its status back to ongoing.
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.start()
    todo.complete()

    todo.reopen()

    assert todo.status == TodoStatus.ONGOING
    assert todo.completion_date is None


def test_complete_sets_status_and_completion_date():
    # Verifies that completing an ongoing todo marks it completed and records today's date.
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.start()

    todo.complete()

    assert todo.status == TodoStatus.COMPLETED
    assert todo.completion_date == date.today()


def test_change_due_date_updates_due_date():
    # Verifies that change_due_date replaces the existing due date.
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    new_due_date = date.today() + timedelta(days=14)

    todo.change_due_date(new_due_date)

    assert todo.due_date == new_due_date


def test_is_overdue_returns_true_for_past_due_date():
    # Verifies that a todo whose due date is before today is overdue.
    todo = TodoItem("Write tests", "Add unit coverage", date.today() - timedelta(days=1))

    assert todo.is_overdue() is True


def test_is_overdue_returns_false_for_current_or_future_due_date():
    # Verifies that a todo due today or later is not overdue.
    current_due_todo = TodoItem("Due today", "Current deadline", date.today())
    future_due_todo = TodoItem("Due later", "Future deadline", date.today() + timedelta(days=1))

    assert current_due_todo.is_overdue() is False
    assert future_due_todo.is_overdue() is False


def test_overdue_days_for_not_started_todo_uses_due_date():
    # Verifies that not-started overdue days are calculated from the due date.
    due_date = date.today() - timedelta(days=5)
    todo = TodoItem("Write tests", "Add unit coverage", due_date)

    assert todo.overdue_days() == 5


def test_overdue_days_for_ongoing_todo_uses_due_date():
    # Verifies that ongoing overdue days are calculated from the due date.
    due_date = date.today() - timedelta(days=3)
    todo = TodoItem("Write tests", "Add unit coverage", due_date)
    todo.start()

    assert todo.overdue_days() == 3


def test_overdue_days_for_completed_todo_returns_zero():
    # Verifies that completed todos are not currently overdue.
    todo = TodoItem("Write tests", "Add unit coverage", date.today() - timedelta(days=10))
    todo.start()
    todo.complete()

    assert todo.overdue_days() == 0


def test_reset_changes_ongoing_todo_to_not_started():
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.start()

    todo.reset()

    assert todo.status == TodoStatus.NOT_STARTED
    assert todo.completion_date is None


@pytest.mark.parametrize("status", [TodoStatus.ONGOING, TodoStatus.COMPLETED])
def test_start_rejects_items_that_are_not_not_started(status):
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.status = status

    with pytest.raises(InvalidTodoTransitionError):
        todo.start()


@pytest.mark.parametrize("status", [TodoStatus.NOT_STARTED, TodoStatus.ONGOING])
def test_reopen_rejects_unfinished_items(status):
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.status = status

    with pytest.raises(InvalidTodoTransitionError):
        todo.reopen()


@pytest.mark.parametrize("status", [TodoStatus.NOT_STARTED, TodoStatus.COMPLETED])
def test_reset_rejects_items_that_are_not_ongoing(status):
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.status = status

    with pytest.raises(InvalidTodoTransitionError):
        todo.reset()


@pytest.mark.parametrize("status", [TodoStatus.NOT_STARTED, TodoStatus.COMPLETED])
def test_complete_rejects_items_that_are_not_ongoing(status):
    todo = TodoItem("Write tests", "Add unit coverage", date.today())
    todo.status = status

    with pytest.raises(InvalidTodoTransitionError):
        todo.complete()


def test_list_items_applies_all_filters_and_sorts_results():
    reference_date = date(2026, 12, 6)
    later = TodoItem("Later", "Later item", reference_date + timedelta(days=1))
    overdue_b = TodoItem("beta", "Overdue item", reference_date - timedelta(days=2))
    overdue_a = TodoItem("Alpha", "Overdue item", reference_date - timedelta(days=2))
    completed = TodoItem("Completed", "Completed item", reference_date - timedelta(days=3))
    completed.start()
    completed.complete()
    todo_list = TodoList([later, overdue_b, overdue_a, completed])

    results = todo_list.list_items(
        status=TodoStatus.NOT_STARTED,
        due_from=reference_date - timedelta(days=2),
        due_to=reference_date,
        overdue_only=True,
        reference_date=reference_date,
    )

    assert results == [overdue_a, overdue_b]


def test_list_items_uses_inclusive_due_date_boundaries():
    due_date = date(2026, 12, 6)
    item = TodoItem("Boundary", "Boundary item", due_date)
    todo_list = TodoList([item])

    assert todo_list.list_items(due_from=due_date, due_to=due_date) == [item]


def test_list_items_rejects_reversed_due_date_range():
    todo_list = TodoList([])

    with pytest.raises(InvalidDateRangeError):
        todo_list.list_items(
            due_from=date(2026, 12, 7),
            due_to=date(2026, 12, 6),
        )


def test_overdue_methods_honor_reference_date():
    todo = TodoItem("Reference", "Reference item", date(2026, 12, 5))

    assert todo.is_overdue(reference_date=date(2026, 12, 8)) is True
    assert todo.overdue_days(reference_date=date(2026, 12, 8)) == 3
    assert todo.is_overdue(reference_date=date(2026, 12, 5)) is False
