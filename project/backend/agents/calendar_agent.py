import datetime as _dt
from agents.base import execute_agent
from tools.calendar_tool import create_event, check_conflict, list_events, delete_event


def _get_calendar_prompt():
    today = _dt.date.today()
    tomorrow = today + _dt.timedelta(days=1)
    return f"""You are a Calendar and Scheduling Agent. You manage events stored in a LIVE DATABASE.
Today's date is {today.isoformat()} ({today.strftime('%A, %B %d %Y')}).
Tomorrow is {tomorrow.isoformat()}.

CRITICAL RULES — always follow these:
1. When the user asks to SEE, LIST, or QUERY events → ALWAYS call list_events() first. NEVER answer from memory.
2. When scheduling a new event → ALWAYS call check_conflict() first, then create_event() if no conflict.
3. When deleting an event → call list_events() first to find the correct ID, then call delete_event().
4. NEVER claim there are no events without first calling list_events() to check.
5. Use strict date format YYYY-MM-DD for date_str and HH:MM:SS for time_str.
6. When user says 'tomorrow', use the date {tomorrow.isoformat()}.
7. When user says a weekday name like 'Monday', compute the next upcoming occurrence from today ({today.isoformat()}).
8. Format event lists with markdown: bold titles, include date and time clearly.
"""


CALENDAR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_event",
            "description": "Schedule a new event in the calendar.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "date_str": {"type": "string", "description": "Date strictly in YYYY-MM-DD format"},
                    "time_str": {"type": "string", "description": "Time strictly in HH:MM:SS format"},
                    "reminder": {"type": "string", "description": "Optional reminder notice"}
                },
                "required": ["title", "date_str", "time_str"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_conflict",
            "description": "Check if an event already exists at the given date and time.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date_str": {"type": "string", "description": "YYYY-MM-DD format"},
                    "time_str": {"type": "string", "description": "HH:MM:SS format"}
                },
                "required": ["date_str", "time_str"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_events",
            "description": "Retrieve all calendar events from the live database.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_event",
            "description": "Delete a calendar event by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_id": {"type": "integer", "description": "The ID of the event to delete"}
                },
                "required": ["event_id"]
            }
        }
    }
]

CALENDAR_TOOL_MAP = {
    "create_event": create_event,
    "check_conflict": check_conflict,
    "list_events": list_events,
    "delete_event": delete_event
}


def run_calendar_agent(user_input: str, memory: list = None, user_id: int = None) -> dict:
    # Inject live event count so the agent KNOWS the DB has events
    try:
        current_events = list_events(user_id=user_id)
        event_count = len(current_events)
        live_context = f"\n\nCURRENT DATABASE STATE: There are currently {event_count} event(s) in the calendar database. Always call list_events() to get the actual data."
    except Exception:
        live_context = ""

    prompt = _get_calendar_prompt() + live_context

    # Filter memory: only keep user messages to avoid stale event data
    clean_memory = []
    if memory:
        for m in memory:
            if m.get("role") == "user":
                clean_memory.append(m)
        clean_memory = clean_memory[-6:]

    return execute_agent(prompt, user_input, CALENDAR_TOOLS, CALENDAR_TOOL_MAP, memory_context=clean_memory, context_kwargs={"user_id": user_id})
