import json
from datetime import date
from uuid import UUID

import pytest

from todo_mcp_server.domain_layer.domain_models import TodoList, TodoStatus
from todo_mcp_server.service_layer.repository import JSONTodoListRepository


def test_load_returns_empty_todo_list_when_repository_file_does_not_exist(tmp_path):
    repository = JSONTodoListRepository(tmp_path / "todos.json")

    todo_list = repository.load()

    assert todo_list.todo_items == []


def test_save_and_load_round_trip_preserves_todo_item_fields(tmp_path):
    repository = JSONTodoListRepository(tmp_path / "todos.json")
    todo_list = TodoList([])
    item = todo_list.add_item("Write docs", "Document service layer", date(2026, 12, 31))
    item.start()
    item.complete()

    repository.save(todo_list)
    loaded_list = repository.load()
    loaded_item = loaded_list.todo_items[0]

    assert len(loaded_list.todo_items) == 1
    assert loaded_item.name == "Write docs"
    assert loaded_item.details == "Document service layer"
    assert loaded_item.status == TodoStatus.COMPLETED
    assert loaded_item.due_date == date(2026, 12, 31)
    assert loaded_item.completion_date == item.completion_date
    assert loaded_item.todo_id == item.todo_id
    assert isinstance(loaded_item.todo_id, UUID)


def test_load_raises_value_error_for_invalid_json(tmp_path):
    repository_file = tmp_path / "todos.json"
    repository_file.write_text("{ invalid", encoding="utf-8")
    repository = JSONTodoListRepository(repository_file)

    with pytest.raises(ValueError, match="not valid JSON"):
        repository.load()


def test_load_raises_value_error_for_unsupported_schema_version(tmp_path):
    repository_file = tmp_path / "todos.json"
    repository_file.write_text(
        json.dumps({"version": 999, "todo_items": []}),
        encoding="utf-8",
    )
    repository = JSONTodoListRepository(repository_file)

    with pytest.raises(ValueError, match="Unsupported todo repository schema version"):
        repository.load()


def test_load_raises_value_error_for_invalid_todo_item_payload(tmp_path):
    repository_file = tmp_path / "todos.json"
    repository_file.write_text(
        json.dumps(
            {
                "version": 1,
                "todo_items": [
                    {
                        "todo_id": "not-a-uuid",
                        "name": "Bad item",
                        "details": "Invalid payload",
                        "status": "not_started",
                        "due_date": "2026-12-31",
                        "completion_date": None,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    repository = JSONTodoListRepository(repository_file)

    with pytest.raises(ValueError, match="Invalid todo_id UUID value"):
        repository.load()
