from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.db import init_db
from api.routes import router
from auth.auth_routes import auth_router
from scheduler import init_scheduler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Multi-Agent Productivity Assistant",
    description="A robust backend built with agents handling complex task workflows.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

scheduler = None

@app.on_event("startup")
def on_startup():
    global scheduler
    logger.info("Initializing database...")
    init_db()
    logger.info("Initializing Background Scheduler...")
    scheduler = init_scheduler()

@app.on_event("shutdown")
def on_shutdown():
    global scheduler
    if scheduler:
        scheduler.shutdown()
        logger.info("Background Scheduler shutdown.")

app.include_router(router)
app.include_router(auth_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
