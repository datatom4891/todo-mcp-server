from datetime import date, timedelta

from src.todo_mcp_server.domain_layer.domain_models import TodoItem

todo = TodoItem("write mcp server",
                "create a todo mcp server using fastmcp",
                date.today() - timedelta(days=10))

print(todo.is_overdue())