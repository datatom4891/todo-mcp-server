from __future__ import annotations

from datetime import date

from todo_mcp_server.domain_layer.domain_models import TodoList, TodoStatus
from todo_mcp_server.service_layer.manager import TodoListManager


class SpyRepository:
    def __init__(self, loaded_list: TodoList | None = None) -> None:
        self.loaded_list = loaded_list if loaded_list is not None else TodoList([])
        self.saved_lists: list[TodoList] = []
        self.load_call_count = 0

    def load(self) -> TodoList:
        self.load_call_count += 1
        return self.loaded_list

    def save(self, todo_list: TodoList) -> None:
        self.saved_lists.append(todo_list)


def test_manager_initialization_loads_todo_list_from_repository():
    loaded_list = TodoList([])
    loaded_list.add_item("Existing", "Loaded from repository", date(2026, 12, 15))
    repository = SpyRepository(loaded_list=loaded_list)

    manager = TodoListManager(repository=repository)  # type: ignore[arg-type]

    assert repository.load_call_count == 1
    assert len(manager.todo_list.todo_items) == 1
    assert manager.todo_list.todo_items[0].name == "Existing"


def test_create_todo_persists_changes_through_repository():
    repository = SpyRepository()
    manager = TodoListManager(repository=repository)  # type: ignore[arg-type]

    created = manager.create_todo("Write tests", "Add manager tests", date(2026, 12, 20))

    assert created.name == "Write tests"
    assert len(manager.todo_list.todo_items) == 1
    assert len(repository.saved_lists) == 1
    assert repository.saved_lists[0] is manager.todo_list


def test_status_transition_operations_update_status_and_persist():
    repository = SpyRepository()
    manager = TodoListManager(repository=repository)  # type: ignore[arg-type]
    item = manager.create_todo("Transition", "Lifecycle test", date(2026, 12, 21))

    manager.start_todo(item.todo_id)
    assert manager.get_todo(item.todo_id).status == TodoStatus.ONGOING

    manager.complete_todo(item.todo_id)
    assert manager.get_todo(item.todo_id).status == TodoStatus.COMPLETED

    manager.reopen_todo(item.todo_id)
    assert manager.get_todo(item.todo_id).status == TodoStatus.ONGOING

    manager.reset_todo(item.todo_id)
    assert manager.get_todo(item.todo_id).status == TodoStatus.NOT_STARTED
    assert len(repository.saved_lists) == 5


def test_update_and_remove_operations_persist_changes():
    repository = SpyRepository()
    manager = TodoListManager(repository=repository)  # type: ignore[arg-type]
    item = manager.create_todo("Edit me", "Initial details", date(2026, 12, 25))

    manager.update_todo_details(item.todo_id, "Updated details")
    manager.update_todo_due_date(item.todo_id, date(2026, 12, 31))
    removed = manager.remove_todo(item.todo_id)

    assert removed.todo_id == item.todo_id
    assert manager.todo_list.todo_items == []
    assert len(repository.saved_lists) == 4


def test_reload_replaces_current_in_memory_todo_list():
    initial = TodoList([])
    replacement = TodoList([])
    replacement.add_item("Replacement", "Loaded on reload", date(2026, 12, 30))
    repository = SpyRepository(loaded_list=initial)
    manager = TodoListManager(repository=repository)  # type: ignore[arg-type]
    repository.loaded_list = replacement

    reloaded = manager.reload()

    assert repository.load_call_count == 2
    assert reloaded is replacement
    assert manager.todo_list is replacement
