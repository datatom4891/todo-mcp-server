from __future__ import annotations

import json
import os
import tempfile
from datetime import date
from pathlib import Path
from typing import Any
from uuid import UUID

from todo_mcp_server.domain_layer.domain_models import TodoItem, TodoList, TodoStatus


class JSONTodoListRepository:
    """Persist and restore a TodoList from a JSON file."""

    SCHEMA_VERSION = 1

    def __init__(self, file_path: str | Path) -> None:
        self._file_path = Path(file_path)

    def load(self) -> TodoList:
        """
        Load a TodoList from disk.

        If the file does not exist yet, return an empty TodoList.
        """
        if not self._file_path.exists():
            return TodoList([])

        try:
            raw_payload = self._file_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise RuntimeError(f"Unable to read todo repository file: {self._file_path}") from exc

        try:
            payload = json.loads(raw_payload)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Repository file is not valid JSON: {self._file_path}") from exc

        return self._deserialize_todo_list(payload)

    def save(self, todo_list: TodoList) -> None:
        """Serialize and atomically persist a TodoList to disk."""
        payload = self._serialize_todo_list(todo_list)
        serialized = json.dumps(payload, indent=2, ensure_ascii=True)
        self._atomic_write(serialized)

    def _serialize_todo_list(self, todo_list: TodoList) -> dict[str, Any]:
        """
        Serializes a TodoList object into a dictionary.
        :param todo_list: TodoList object
        :return: todo-list dictionary
        """

        return {
            "version": self.SCHEMA_VERSION,
            "todo_items": [self._serialize_todo_item(item) for item in todo_list.todo_items],
        }

    def _serialize_todo_item(self, item: TodoItem) -> dict[str, Any]:
        """
        Serializes a TodoItem object into a dictionary.
        :param item: TodoItem object
        :return: todo-item dictionary
        """
        return {
            "todo_id": str(item.todo_id),
            "name": item.name,
            "details": item.details,
            "status": item.status.value,
            "due_date": item.due_date.isoformat(),
            "completion_date": item.completion_date.isoformat() if item.completion_date is not None else None,
        }

    def _deserialize_todo_list(self, payload: Any) -> TodoList:
        """
        Deserialize a todo-list payload dictionary into a TodoList.
        :param payload: Parsed todo-list dictionary from repository JSON
        :return: Deserialized TodoList object
        """

        if not isinstance(payload, dict):
            raise TypeError("Repository payload must be a JSON object")

        version = payload.get("version")
        if version != self.SCHEMA_VERSION:
            raise ValueError(
                f"Unsupported todo repository schema version: {version}. "
                f"Expected: {self.SCHEMA_VERSION}"
            )

        todo_items_data = payload.get("todo_items")
        if not isinstance(todo_items_data, list):
            raise TypeError("Repository payload must contain a 'todo_items' list")

        todo_items = [self._deserialize_todo_item(item_payload) for item_payload in todo_items_data]
        return TodoList(todo_items)

    def _deserialize_todo_item(self, payload: Any) -> TodoItem:
        """
        Deserialize a todo-item payload dictionary into a TodoItem.
        :param payload: Parsed todo-item mapping from repository JSON.
        :return: Deserialized TodoItem object
        """
        if not isinstance(payload, dict):
            raise TypeError("Todo item payload must be a JSON object")

        name = payload.get("name")
        details = payload.get("details")
        status_value = payload.get("status")
        due_date_value = payload.get("due_date")
        completion_date_value = payload.get("completion_date")
        todo_id_value = payload.get("todo_id")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Todo item must contain a non-empty string 'name'")
        if not isinstance(details, str):
            raise TypeError("Todo item must contain a string 'details'")
        if not isinstance(status_value, str):
            raise TypeError("Todo item must contain a string 'status'")
        if not isinstance(due_date_value, str):
            raise TypeError("Todo item must contain an ISO date string 'due_date'")
        if completion_date_value is not None and not isinstance(completion_date_value, str):
            raise ValueError("'completion_date' must be null or an ISO date string")
        if not isinstance(todo_id_value, str):
            raise TypeError("Todo item must contain a UUID string 'todo_id'")

        try:
            due_date = date.fromisoformat(due_date_value)
        except ValueError as exc:
            raise ValueError(f"Invalid due_date value: {due_date_value}") from exc

        try:
            status = TodoStatus(status_value)
        except ValueError as exc:
            valid_statuses = ", ".join(member.value for member in TodoStatus)
            raise ValueError(f"Invalid status value: {status_value}. Expected one of: {valid_statuses}") from exc

        if completion_date_value is None:
            completion_date: date | None = None
        else:
            try:
                completion_date = date.fromisoformat(completion_date_value)
            except ValueError as exc:
                raise ValueError(f"Invalid completion_date value: {completion_date_value}") from exc

        try:
            todo_id = UUID(todo_id_value)
        except ValueError as exc:
            raise ValueError(f"Invalid todo_id UUID value: {todo_id_value}") from exc

        todo_item = TodoItem(name=name, details=details, due_date=due_date)
        todo_item.status = status
        todo_item.completion_date = completion_date
        todo_item.todo_id = todo_id
        return todo_item

    def _atomic_write(self, payload: str) -> None:
        """
        Write serialized TodoList JSON to a temporary file in the same
        directory, then atomically replace the target repository
        file with the temporary file contents.

        :param payload: serialized TodoList JSON string
        :return:
        """
        self._file_path.parent.mkdir(parents=True, exist_ok=True)

        temp_file_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._file_path.parent,
                delete=False,
            ) as temp_file:
                temp_file.write(payload)
                temp_file.flush()
                os.fsync(temp_file.fileno())
                temp_file_path = temp_file.name

            os.replace(temp_file_path, self._file_path)
        except OSError as exc:
            raise RuntimeError(f"Unable to persist todo repository file: {self._file_path}") from exc
        finally:
            if temp_file_path is not None:
                temp_path = Path(temp_file_path)
                if temp_path.exists():
                    try:
                        temp_path.unlink()
                    except OSError:
                        pass