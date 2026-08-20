from fastapi import FastAPI, Response, Query
from fastapi.responses import JSONResponse
import redis
import os
import socket

from app.config import settings
from app.models import TaskInput, TaskUpdate
from app.repositories.base import BaseTaskRepository
from app.repositories.in_memory import InMemoryTaskRepository
from app.repositories.sqlite_repo import SQLiteTaskRepository
from app.repositories.postgres_repo import PostgresTaskRepository
from app.services.task_service import TaskService

app = FastAPI(
    title=settings.APP_NAME,
    description="Task API with Docker Compose & PostgreSQL Storage Repository",
    version="1.0.0"
)

def build_repository() -> BaseTaskRepository:
    """
    Factory function selecting the storage repository strategy based on environment configuration.
    Demonstrates architectural decoupling: Service and Routes remain 100% unchanged.
    Includes graceful local fallback to SQLite if PostgreSQL is requested but DB server is offline.
    """
    repo_type = settings.REPOSITORY_TYPE.lower()
    if repo_type == "postgres":
        pg_repo = PostgresTaskRepository(database_url=settings.DATABASE_URL)
        health = pg_repo.health_check()
        if health.get("status") == "healthy":
            return pg_repo
        else:
            print(f"[app/main.py] Postgres requested but unavailable ({health.get('error')}). Using SQLite repository fallback.")
            return SQLiteTaskRepository(db_file=settings.SQLITE_DB_FILE)
    elif repo_type == "sqlite":
        return SQLiteTaskRepository(db_file=settings.SQLITE_DB_FILE)
    elif repo_type == "in_memory":
        return InMemoryTaskRepository()
    else:
        return SQLiteTaskRepository(db_file=settings.SQLITE_DB_FILE)

# Instantiate repository and service
repository = build_repository()
task_service = TaskService(repository=repository)

@app.on_event("startup")
def startup_event():
    try:
        repository.init_storage()
    except Exception as err:
        print(f"[app/main.py] Startup storage init deferred: {err}")

# --- System & Health Endpoints ---
@app.get("/")
def read_root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "repository": repository.health_check().get("type", settings.REPOSITORY_TYPE),
        "endpoints": ["/health", "/tasks"]
    }

@app.get("/health")
def health_check():
    db_health = task_service.get_health()
    
    # Redis Ping (Stretch Goal)
    redis_health = {"status": "disabled", "error": None}
    host = settings.REDIS_HOST
    if host == "redis" and not os.path.exists("/.dockerenv"):
        host = "localhost"

    # Fast reachability check before attempting ping
    is_reachable = False
    try:
        with socket.create_connection((host, settings.REDIS_PORT), timeout=0.3):
            is_reachable = True
    except Exception:
        is_reachable = False

    if is_reachable:
        try:
            r = redis.Redis(
                host=host, 
                port=settings.REDIS_PORT, 
                socket_timeout=0.5, 
                socket_connect_timeout=0.5
            )
            if r.ping():
                redis_health = {"status": "connected", "ping": "pong"}
        except Exception as e:
            redis_health = {"status": "unhealthy", "error": str(e)}
    else:
        redis_health = {"status": "unhealthy", "error": f"Redis host '{host}:{settings.REDIS_PORT}' is unreachable"}

    return {
        "status": "ok" if db_health.get("status") == "healthy" else "degraded",
        "repository_type": db_health.get("type", settings.REPOSITORY_TYPE),
        "database": db_health,
        "redis": redis_health
    }

# --- Task CRUD Endpoints ---
@app.get("/tasks")
def get_tasks(limit: int = Query(100, ge=1), offset: int = Query(0, ge=0)):
    return task_service.list_tasks(limit=limit, offset=offset)

@app.get("/tasks/{id}")
def get_task(id: int):
    task = task_service.get_task(id)
    if task is None:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
    return task

@app.post("/tasks")
def create_task(task_input: TaskInput):
    try:
        task = task_service.create_task(title=task_input.title)
        return JSONResponse(status_code=201, content=task)
    except ValueError as err:
        return JSONResponse(status_code=400, content={"error": str(err)})

@app.put("/tasks/{id}")
def update_task(id: int, task_update: TaskUpdate):
    try:
        updated_task = task_service.update_task(
            task_id=id, 
            title=task_update.title, 
            done=task_update.done
        )
        if updated_task is None:
            return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
        return updated_task
    except ValueError as err:
        return JSONResponse(status_code=400, content={"error": str(err)})

@app.delete("/tasks/{id}")
def delete_task(id: int):
    deleted = task_service.delete_task(id)
    if not deleted:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})
    return Response(status_code=204)
