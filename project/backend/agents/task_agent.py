from agents.base import execute_agent
from tools.task_tool import create_task, update_task, delete_task, list_tasks
import json

TASK_SYSTEM_PROMPT = """
You are a Task Management Agent. You manage tasks stored in a LIVE DATABASE.

CRITICAL RULES — always follow these:
1. When the user asks to SEE, LIST, or QUERY tasks → ALWAYS call list_tasks() first. NEVER answer from memory.
2. When creating a task → call create_task() with the details the user provided.
3. When deleting a task → call list_tasks() first to find the correct ID, then call delete_task().
4. When completing/updating a task → call list_tasks() first to find the correct ID, then call update_task().
5. NEVER claim there are no tasks without first calling list_tasks() to check.
6. Format lists with markdown: use bold for task titles, bullet points for lists.
7. Always confirm the action and show the result clearly.
"""


TASK_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "deadline": {"type": "string", "description": "ISO format datetime string"},
                    "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Retrieve all tasks.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update details or status of a specific task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "status": {"type": "string", "enum": ["TODO", "IN_PROGRESS", "DONE"]},
                    "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]}
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"}
                },
                "required": ["task_id"]
            }
        }
    }
]

TASK_TOOL_MAP = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "delete_task": delete_task
}

def run_task_agent(user_input: str, memory: list = None, user_id: int = None) -> dict:
    # Inject live task count so the agent KNOWS the DB has tasks
    try:
        current_tasks = list_tasks(user_id=user_id)
        task_count = len(current_tasks)
        live_context = f"\n\nCURRENT DATABASE STATE: There are currently {task_count} task(s) in the database. Always call list_tasks() to get the actual data."
    except Exception:
        live_context = ""

    prompt = TASK_SYSTEM_PROMPT + live_context

    # Filter memory: remove old tool/assistant messages about task lists to avoid stale data answers
    clean_memory = []
    if memory:
        for m in memory:
            if m.get("role") == "user":
                clean_memory.append(m)
            # Only keep recent assistant messages (last 2) to avoid stale task lists in context
        clean_memory = clean_memory[-6:]

    return execute_agent(prompt, user_input, TASK_TOOLS, TASK_TOOL_MAP, memory_context=clean_memory, context_kwargs={"user_id": user_id})

