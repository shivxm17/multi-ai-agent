from apscheduler.schedulers.background import BackgroundScheduler
import datetime
from database.db import SessionLocal
from database.models import Event
import logging

logger = logging.getLogger(__name__)

def check_reminders():
    # Simplistic reminder check. In a real system, you would check `reminder` string offset against current time
    db = SessionLocal()
    try:
        now = datetime.datetime.now()
        upcoming_events = db.query(Event).filter(Event.date == now.date()).all()
        for event in upcoming_events:
            # Just logging for background task demonstration
            logger.info(f"REMINDER: Event '{event.title}' scheduled for {event.time} today. Note: {event.reminder}")
    finally:
        db.close()

def init_scheduler():
    scheduler = BackgroundScheduler()
    # Run every minute
    scheduler.add_job(check_reminders, 'interval', minutes=1)
    scheduler.start()
    logger.info("Background job scheduler started.")
    return scheduler
