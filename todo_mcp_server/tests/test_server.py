from __future__ import annotations

from datetime import date

import pytest

from todo_mcp_server.server import create_server


async def _call_tool(server_name, tool_name: str, arguments: dict[str, object]) -> dict[str, object]:
    result = await server_name.call_tool(tool_name, arguments)
    assert result.structured_content is not None
    return result.structured_content


@pytest.mark.asyncio
async def test_create_and_get_todo_tools(tmp_path):
    server = create_server(repository_path=tmp_path / "todos.json")

    created = await _call_tool(
        server,
        "create_todo",
        {
            "name": "Write server",
            "details": "Implement MCP tools",
            "due_date": "2026-12-30",
        },
    )
    assert created["ok"] is True
    created_data = created["data"]
    assert isinstance(created_data, dict)
    todo_id = created_data["todo_id"]

    fetched = await _call_tool(server, "get_todo", {"todo_id": todo_id})
    assert fetched["ok"] is True
    fetched_data = fetched["data"]
    assert isinstance(fetched_data, dict)
    assert fetched_data["name"] == "Write server"
    assert fetched_data["details"] == "Implement MCP tools"
    assert fetched_data["status"] == "not_started"


@pytest.mark.asyncio
async def test_lifecycle_and_list_tools(tmp_path):
    server = create_server(repository_path=tmp_path / "todos.json")

    created = await _call_tool(
        server,
        "create_todo",
        {
            "name": "Lifecycle",
            "details": "Validate transitions",
            "due_date": "2026-12-10",
        },
    )
    created_data = created["data"]
    assert isinstance(created_data, dict)
    todo_id = created_data["todo_id"]

    started = await _call_tool(server, "start_todo", {"todo_id": todo_id})
    assert started["ok"] is True
    started_data = started["data"]
    assert isinstance(started_data, dict)
    assert started_data["status"] == "ongoing"

    completed = await _call_tool(server, "complete_todo", {"todo_id": todo_id})
    assert completed["ok"] is True
    completed_data = completed["data"]
    assert isinstance(completed_data, dict)
    assert completed_data["status"] == "completed"

    listed = await _call_tool(
        server,
        "list_todos",
        {"status": "completed", "reference_date": date(2026, 12, 12).isoformat()},
    )
    assert listed["ok"] is True
    listed_data = listed["data"]
    assert isinstance(listed_data, list)
    assert len(listed_data) == 1
    assert listed_data[0]["todo_id"] == todo_id


@pytest.mark.asyncio
async def test_create_todo_returns_error_payload_for_duplicates(tmp_path):
    server = create_server(repository_path=tmp_path / "todos.json")
    arguments = {
        "name": "Duplicate",
        "details": "First item",
        "due_date": "2026-12-20",
    }

    first = await _call_tool(server, "create_todo", arguments)
    assert first["ok"] is True

    duplicate = await _call_tool(server, "create_todo", arguments)
    assert duplicate["ok"] is False
    error = duplicate["error"]
    assert isinstance(error, dict)
    assert error["type"] == "DuplicateTodoError"


@pytest.mark.asyncio
async def test_complete_todo_returns_error_payload_for_invalid_transition(tmp_path):
    server = create_server(repository_path=tmp_path / "todos.json")
    created = await _call_tool(
        server,
        "create_todo",
        {
            "name": "Invalid transition",
            "details": "Complete without start",
            "due_date": "2026-12-22",
        },
    )
    created_data = created["data"]
    assert isinstance(created_data, dict)
    todo_id = created_data["todo_id"]

    completed = await _call_tool(server, "complete_todo", {"todo_id": todo_id})
    assert completed["ok"] is False
    error = completed["error"]
    assert isinstance(error, dict)
    assert error["type"] == "InvalidTodoTransitionError"


@pytest.mark.asyncio
async def test_remove_todo_returns_error_payload_for_missing_item(tmp_path):
    server = create_server(repository_path=tmp_path / "todos.json")

    removed = await _call_tool(
        server,
        "remove_todo",
        {"todo_id": "00000000-0000-0000-0000-000000000001"},
    )
    assert removed["ok"] is False
    error = removed["error"]
    assert isinstance(error, dict)
    assert error["type"] == "TodoNotFoundError"
