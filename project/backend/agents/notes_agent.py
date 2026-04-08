from agents.base import execute_agent
from tools.notes_tool import create_note, search_notes, list_notes, delete_note

NOTES_SYSTEM_PROMPT = """
You are a Notes Agent. You manage notes stored in a LIVE DATABASE.

CRITICAL RULES — always follow these:
1. When the user asks to SEE, LIST, or QUERY notes → ALWAYS call list_notes() first. NEVER answer from memory.
2. When creating a note → call create_note() with the details the user provided.
3. When searching notes → call search_notes() with the relevant query.
4. When deleting a note → call list_notes() first to find the correct ID, then call delete_note().
5. NEVER claim there are no notes without first calling list_notes() to check.
6. You can save tags along with notes (comma separated).
7. Format note lists with markdown: bold titles, show content preview and tags clearly.
8. Always confirm the action taken and show the result.
"""

NOTES_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_note",
            "description": "Create a new note in the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "tags": {"type": "string", "description": "Comma separated tags"}
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_notes",
            "description": "Search notes by query string matching title, content, or tags.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "Retrieve all stored notes from the live database.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_note",
            "description": "Delete a note by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "note_id": {"type": "integer", "description": "The ID of the note to delete"}
                },
                "required": ["note_id"]
            }
        }
    }
]

NOTES_TOOL_MAP = {
    "create_note": create_note,
    "search_notes": search_notes,
    "list_notes": list_notes,
    "delete_note": delete_note
}


def run_notes_agent(user_input: str, memory: list = None, user_id: int = None) -> dict:
    # Inject live note count so the agent KNOWS the DB has notes
    try:
        current_notes = list_notes(user_id=user_id)
        note_count = len(current_notes)
        live_context = f"\n\nCURRENT DATABASE STATE: There are currently {note_count} note(s) in the database. Always call list_notes() to get the actual data."
    except Exception:
        live_context = ""

    prompt = NOTES_SYSTEM_PROMPT + live_context

    # Filter memory: only keep user messages to avoid stale note data
    clean_memory = []
    if memory:
        for m in memory:
            if m.get("role") == "user":
                clean_memory.append(m)
        clean_memory = clean_memory[-6:]

    return execute_agent(prompt, user_input, NOTES_TOOLS, NOTES_TOOL_MAP, memory_context=clean_memory, context_kwargs={"user_id": user_id})
