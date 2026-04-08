from agents.base import execute_agent
from agents.task_agent import run_task_agent
from agents.calendar_agent import run_calendar_agent
from agents.notes_agent import run_notes_agent

WORKFLOW_SYSTEM_PROMPT = """
You are a Workflow Agent responsible for handling complex, multi-step user requests.
When a user asks for something that requires multiple domains (e.g., "Exam Monday preparation", which means tasks, calendar reminders, and notes), you break it into steps and execute them.
You have tools to delegate specific instructions to the Task Agent, Calendar Agent, and Notes Agent.
You must manage execution order.
Output a summary of what actions were taken across all agents.
"""

# Re-wrap sub-agent calls to extract just the response string if needed, 
# or just pass the full dict back for deeper reasoning logs.
def delegate_task(instruction: str, user_id: int = None):
    res = run_task_agent(instruction, user_id=user_id)
    return res

def delegate_calendar(instruction: str, user_id: int = None):
    res = run_calendar_agent(instruction, user_id=user_id)
    return res

def delegate_notes(instruction: str, user_id: int = None):
    res = run_notes_agent(instruction, user_id=user_id)
    return res


WORKFLOW_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "delegate_task",
            "description": "Send instructions to the Task Agent to create or manage tasks. E.g. 'Create study tasks for AI Exam'",
            "parameters": {
                "type": "object",
                "properties": {
                    "instruction": {"type": "string"}
                },
                "required": ["instruction"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delegate_calendar",
            "description": "Send instructions to the Calendar Agent to manage scheduling. E.g. 'Schedule study session on Sunday at 5pm'",
            "parameters": {
                "type": "object",
                "properties": {
                    "instruction": {"type": "string"}
                },
                "required": ["instruction"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delegate_notes",
            "description": "Send instructions to the Notes Agent to keep references. E.g. 'Create note placeholder for Exam Prep'",
            "parameters": {
                "type": "object",
                "properties": {
                    "instruction": {"type": "string"}
                },
                "required": ["instruction"]
            }
        }
    }
]

WORKFLOW_TOOL_MAP = {
    "delegate_task": delegate_task,
    "delegate_calendar": delegate_calendar,
    "delegate_notes": delegate_notes
}

def run_workflow_agent(user_input: str, memory: list = None, user_id: int = None) -> dict:
    return execute_agent(WORKFLOW_SYSTEM_PROMPT, user_input, WORKFLOW_TOOLS, WORKFLOW_TOOL_MAP, memory_context=memory, context_kwargs={"user_id": user_id})
