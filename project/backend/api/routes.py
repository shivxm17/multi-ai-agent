from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from tools.task_tool import create_task, update_task, delete_task, list_tasks
from tools.calendar_tool import create_event, check_conflict, list_events, delete_event
from tools.notes_tool import create_note, search_notes, list_notes, delete_note
from agents.coordinator_agent import route_request
from auth.jwt_handler import get_current_user

router = APIRouter()

class Message(BaseModel):
    role: str
    content: str

class AssistantRequest(BaseModel):
    query: str
    memory: Optional[List[Dict[str, Any]]] = None

class TaskCreateBody(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: Optional[str] = None
    priority: Optional[str] = "MEDIUM"

class TaskUpdateBody(BaseModel):
    completed: Optional[bool] = None
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None

class EventCreateBody(BaseModel):
    title: str
    date_str: str
    time_str: str
    reminder: Optional[str] = None

class NoteCreateBody(BaseModel):
    title: str
    content: str
    tags: Optional[str] = None


# --- Assistant ---
@router.post("/assistant")
def chat_with_assistant(request: AssistantRequest, current_user: dict = Depends(get_current_user)):
    user_id = current_user["user_id"]
    response = route_request(request.query, memory_context=request.memory, user_id=user_id)
    return response


# --- Tasks ---
@router.get("/tasks")
def read_tasks(current_user: dict = Depends(get_current_user)):
    return list_tasks(user_id=current_user["user_id"])

@router.post("/tasks")
def add_task(task: TaskCreateBody, current_user: dict = Depends(get_current_user)):
    import datetime
    dt = None
    if task.deadline:
        try:
            dt = datetime.datetime.fromisoformat(task.deadline)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid ISO deadline string")
    res = create_task(user_id=current_user["user_id"], title=task.title, description=task.description, deadline=dt, priority=task.priority)
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])
    return res

@router.put("/tasks/{task_id}")
def update_task_route(task_id: int, body: TaskUpdateBody, current_user: dict = Depends(get_current_user)):
    res = update_task(
        user_id=current_user["user_id"],
        task_id=task_id,
        completed=body.completed,
        title=body.title,
        description=body.description,
        priority=body.priority,
        status=body.status,
    )
    if "error" in res:
        raise HTTPException(status_code=404, detail=res["error"])
    return res

@router.delete("/tasks/{task_id}")
def remove_task(task_id: int, current_user: dict = Depends(get_current_user)):
    res = delete_task(user_id=current_user["user_id"], task_id=task_id)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res["error"])
    return res


# --- Calendar/Events ---
@router.get("/events")
def read_events(current_user: dict = Depends(get_current_user)):
    return list_events(user_id=current_user["user_id"])

@router.post("/events")
def add_event(event: EventCreateBody, current_user: dict = Depends(get_current_user)):
    res = create_event(user_id=current_user["user_id"], title=event.title, date_str=event.date_str, time_str=event.time_str, reminder=event.reminder)
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])
    return res

@router.delete("/events/{event_id}")
def remove_event(event_id: int, current_user: dict = Depends(get_current_user)):
    res = delete_event(user_id=current_user["user_id"], event_id=event_id)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res["error"])
    return res


# --- Notes ---
@router.get("/notes")
def read_notes(current_user: dict = Depends(get_current_user)):
    return list_notes(user_id=current_user["user_id"])

@router.post("/notes")
def add_note(note: NoteCreateBody, current_user: dict = Depends(get_current_user)):
    res = create_note(user_id=current_user["user_id"], title=note.title, content=note.content, tags=note.tags)
    if "error" in res:
        raise HTTPException(status_code=400, detail=res["error"])
    return res

@router.delete("/notes/{note_id}")
def remove_note(note_id: int, current_user: dict = Depends(get_current_user)):
    res = delete_note(user_id=current_user["user_id"], note_id=note_id)
    if "error" in res:
        raise HTTPException(status_code=404, detail=res["error"])
    return res


# --- Dashboard Stats ---
@router.get("/dashboard")
def get_dashboard(current_user: dict = Depends(get_current_user)):
    uid = current_user["user_id"]
    tasks = list_tasks(user_id=uid)
    events = list_events(user_id=uid)
    notes = list_notes(user_id=uid)
    completed = sum(1 for t in tasks if t.get("completed") or t.get("status") == "DONE")
    return {
        "total_tasks": len(tasks),
        "completed_tasks": completed,
        "upcoming_events": len(events),
        "total_notes": len(notes),
    }
