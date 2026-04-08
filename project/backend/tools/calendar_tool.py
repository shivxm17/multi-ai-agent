import datetime
from typing import List
from database.db import SessionLocal
from database.models import Event

def create_event(user_id: int, title: str, date_str: str, time_str: str, reminder: str = None) -> dict:
    """Create a new calendar event. date_str: YYYY-MM-DD, time_str: HH:MM or HH:MM:SS"""
    db = SessionLocal()
    try:
        try:
            event_date = datetime.date.fromisoformat(date_str)
            # Accept both HH:MM and HH:MM:SS
            if len(time_str) == 5:
                time_str = time_str + ":00"
            event_time = datetime.time.fromisoformat(time_str)
        except Exception:
            return {"error": f"Invalid date/time format. Got date='{date_str}' time='{time_str}'. Use YYYY-MM-DD and HH:MM or HH:MM:SS"}
            
        new_event = Event(user_id=user_id, title=title, date=event_date, time=event_time, reminder=reminder)
        db.add(new_event)
        db.commit()
        db.refresh(new_event)
        return {"id": new_event.id, "title": new_event.title, "date": new_event.date.isoformat(), "time": new_event.time.isoformat()}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

def check_conflict(user_id: int, date_str: str, time_str: str) -> dict:
    """Check if an event already exists at the given date and time."""
    db = SessionLocal()
    try:
        event_date = datetime.date.fromisoformat(date_str)
        event_time = datetime.time.fromisoformat(time_str)
        
        conflict = db.query(Event).filter(Event.user_id == user_id, Event.date == event_date, Event.time == event_time).first()
        if conflict:
            return {"conflict": True, "event": {"id": conflict.id, "title": conflict.title}}
        return {"conflict": False}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

def list_events(user_id: int) -> List[dict]:
    """Retrieve all scheduled events for the user."""
    db = SessionLocal()
    try:
        events = db.query(Event).filter(Event.user_id == user_id).order_by(Event.date, Event.time).all()
        return [{"id": e.id, "title": e.title, "date": e.date.isoformat(), "time": e.time.isoformat(), "reminder": e.reminder} for e in events]
    finally:
        db.close()

def delete_event(user_id: int, event_id: int) -> dict:
    """Delete a calendar event by ID."""
    db = SessionLocal()
    try:
        event = db.query(Event).filter(Event.id == event_id, Event.user_id == user_id).first()
        if not event:
            return {"error": f"Event {event_id} not found"}
        db.delete(event)
        db.commit()
        return {"success": True, "deleted_id": event_id}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

