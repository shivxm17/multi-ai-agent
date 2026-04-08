from typing import List
from database.db import SessionLocal
from database.models import Note

def create_note(user_id: int, title: str, content: str, tags: str = None) -> dict:
    """Create a new note."""
    db = SessionLocal()
    try:
        new_note = Note(user_id=user_id, title=title, content=content, tags=tags)
        db.add(new_note)
        db.commit()
        db.refresh(new_note)
        return {"id": new_note.id, "title": new_note.title, "tags": new_note.tags, "created_at": new_note.created_at.isoformat() if new_note.created_at else None}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

def search_notes(user_id: int, query: str) -> List[dict]:
    """Search notes by title, content, or tags."""
    db = SessionLocal()
    try:
        notes = db.query(Note).filter(
            Note.user_id == user_id,
            (Note.title.ilike(f"%{query}%")) | 
            (Note.content.ilike(f"%{query}%")) | 
            (Note.tags.ilike(f"%{query}%"))
        ).all()
        return [{"id": n.id, "title": n.title, "content": n.content, "tags": n.tags} for n in notes]
    finally:
        db.close()

def list_notes(user_id: int) -> List[dict]:
    """Retrieve all notes for the user."""
    db = SessionLocal()
    try:
        notes = db.query(Note).filter(Note.user_id == user_id).order_by(Note.created_at.desc()).all()
        return [{"id": n.id, "title": n.title, "content": n.content, "tags": n.tags, "created_at": n.created_at.isoformat() if n.created_at else None} for n in notes]
    finally:
        db.close()

def delete_note(user_id: int, note_id: int) -> dict:
    """Delete a note by ID."""
    db = SessionLocal()
    try:
        note = db.query(Note).filter(Note.id == note_id, Note.user_id == user_id).first()
        if not note:
            return {"error": f"Note {note_id} not found"}
        db.delete(note)
        db.commit()
        return {"success": True, "deleted_id": note_id}
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

