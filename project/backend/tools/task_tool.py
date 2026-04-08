from typing import Optional, List
import datetime
from database.db import SessionLocal
from database.models import Task, TaskPriority, TaskStatus

def create_task(user_id: int, title: str, description: str = None, deadline: datetime.datetime = None, priority: str = "MEDIUM") -> dict:
    db = SessionLocal()
    try:
        task_priority = TaskPriority(priority) if priority else TaskPriority.MEDIUM
        new_task = Task(user_id=user_id, title=title, description=description, deadline=deadline, priority=task_priority)
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return {"id": new_task.id, "title": new_task.title, "status": new_task.status.value, "priority": new_task.priority.value}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

def update_task(user_id: int, task_id: int, title: str = None, description: str = None, status: str = None, priority: str = None, deadline: datetime.datetime = None, completed: bool = None) -> dict:
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
        if not task:
            return {"error": "Task not found"}

        if title is not None: task.title = title
        if description is not None: task.description = description
        if priority is not None: task.priority = TaskPriority(priority)
        if deadline is not None: task.deadline = deadline
        # completed bool takes priority over explicit status string
        if completed is True:
            task.status = TaskStatus.DONE
        elif completed is False:
            task.status = TaskStatus.TODO
        elif status is not None:
            task.status = TaskStatus(status)

        db.commit()
        db.refresh(task)
        return {
            "id": task.id,
            "status": task.status.value,
            "title": task.title,
            "completed": task.status == TaskStatus.DONE,
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

def delete_task(user_id: int, task_id: int) -> dict:
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
        if not task:
            return {"error": "Task not found"}
        db.delete(task)
        db.commit()
        return {"status": "success", "message": f"Task {task_id} deleted."}
    except Exception as e:
         return {"error": str(e)}
    finally:
        db.close()

def list_tasks(user_id: int) -> List[dict]:
    db = SessionLocal()
    try:
        tasks = db.query(Task).filter(Task.user_id == user_id).all()
        return [{
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "deadline": t.deadline.isoformat() if t.deadline else None,
            "priority": t.priority.value,
            "status": t.status.value,
            "completed": t.status == TaskStatus.DONE,
            "created_at": t.created_at.isoformat() if t.created_at else None
        } for t in tasks]
    finally:
        db.close()
