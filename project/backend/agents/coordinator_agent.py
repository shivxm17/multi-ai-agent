import json
import time
from openai import OpenAI, RateLimitError
import os
from dotenv import load_dotenv

from agents.task_agent import run_task_agent
from agents.calendar_agent import run_calendar_agent
from agents.notes_agent import run_notes_agent
from agents.workflow_agent import run_workflow_agent
COORDINATOR_SYSTEM_PROMPT = """
You are the primary Coordinator Agent of a Multi-Agent Productivity Assistant.
Your ONLY job is to analyze the user's input and select the best sub-agent to handle it.

ROUTING RULES:
- TASK_AGENT: creating, listing, updating, deleting, or completing tasks/to-dos
- CALENDAR_AGENT: scheduling, listing, or deleting calendar events/meetings
- NOTES_AGENT: creating, searching, or listing notes/information
- WORKFLOW_AGENT: complex multi-domain requests (e.g. "Prepare for exam Sunday", "plan my week", anything needing tasks + calendar + notes together)
- GENERAL_AGENT: general questions ("what can you do?", "help", "how are you?", greetings, anything NOT about tasks/calendar/notes)

Return ONLY a JSON object with:
- "route": one of "TASK_AGENT", "CALENDAR_AGENT", "NOTES_AGENT", "WORKFLOW_AGENT", "GENERAL_AGENT"
- "reasoning": brief explanation of routing decision
"""


def route_request(user_input: str, memory_context: list = None, user_id: int = None) -> dict:
    """Analyze input, route to specific agent, and pass memory contexts."""
    load_dotenv(override=True)
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.groq.com/openai/v1")
    )
    messages = [{"role": "system", "content": COORDINATOR_SYSTEM_PROMPT}]
    if memory_context:
        messages.extend(memory_context)
    messages.append({"role": "user", "content": user_input})
    
    try:
        for attempt in range(4):
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages,
                    response_format={ "type": "json_object" }
                )
                break
            except RateLimitError:
                if attempt < 3:
                    time.sleep(2 ** attempt * 10)
                else:
                    raise
        
        routing_decision = json.loads(response.choices[0].message.content)
        route = routing_decision.get("route", "WORKFLOW_AGENT")
        reasoning_str = routing_decision.get("reasoning", "")
        
        coordinator_log = f"Coordinator routed to {route}. Reason: {reasoning_str}"
        
        if route == "TASK_AGENT":
            result = run_task_agent(user_input, memory_context, user_id=user_id)
        elif route == "CALENDAR_AGENT":
            result = run_calendar_agent(user_input, memory_context, user_id=user_id)
        elif route == "NOTES_AGENT":
            result = run_notes_agent(user_input, memory_context, user_id=user_id)
        elif route == "GENERAL_AGENT":
            result = _handle_general(user_input, client, memory_context)
        else:
            result = run_workflow_agent(user_input, memory_context, user_id=user_id)
            
        # Prepend coordinator reasoning to the agent reasoning array
        result["reasoning"].insert(0, coordinator_log)
        return result
            
    except Exception as e:
        return {"response": f"Coordinator routing failed: {str(e)}", "reasoning": [f"Error: {str(e)}"]}


def _handle_general(user_input: str, client, memory_context: list = None) -> dict:
    """Handle general conversation that doesn't need a specific agent."""
    GENERAL_SYSTEM = """You are a helpful AI Productivity Assistant called AgentManager.
You help users manage tasks, calendar events, and notes.

Your capabilities:
- **Tasks**: Create, list, complete, delete tasks with priorities (LOW/MEDIUM/HIGH)
- **Calendar**: Schedule events, detect conflicts, set reminders
- **Notes**: Create, search, and organize notes with tags
- **Workflows**: Handle complex multi-step requests like "Prepare for my exam Monday"

Be friendly, concise, and helpful. Use markdown formatting in your responses.
If the user asks what you can do, give a clear overview of your capabilities with examples."""

    messages = [{"role": "system", "content": GENERAL_SYSTEM}]
    if memory_context:
        messages.extend(memory_context[-6:])
    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            max_tokens=600,
            temperature=0.7,
        )
        return {
            "response": response.choices[0].message.content,
            "reasoning": ["Routed to General Agent for conversational response"]
        }
    except Exception as e:
        return {"response": "I'm your AI Productivity Assistant! I can manage tasks, schedule events, and take notes. What can I help you with?", "reasoning": [f"General agent fallback: {str(e)}"]}
