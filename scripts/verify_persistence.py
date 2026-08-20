"""
Automated Verification Script for Task API Architecture & Persistence Proof
"""

import os
import sys

# Force sqlite repository type for local test verification run
os.environ["REPOSITORY_TYPE"] = "sqlite"

# Add parent directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import settings
settings.REPOSITORY_TYPE = "sqlite"

from app.repositories.in_memory import InMemoryTaskRepository
from app.repositories.sqlite_repo import SQLiteTaskRepository
from app.repositories.postgres_repo import PostgresTaskRepository
from app.services.task_service import TaskService

def test_repository_layering():
    print("==================================================")
    print("1. Testing Repository Layering & Swapping")
    print("==================================================")
    
    # Test 1: In-Memory Repository
    in_memory_repo = InMemoryTaskRepository()
    in_memory_service = TaskService(repository=in_memory_repo)
    in_memory_repo.init_storage()
    
    task1 = in_memory_service.create_task("Test In-Memory Task")
    assert task1["title"] == "Test In-Memory Task"
    print("  [SUCCESS] InMemoryTaskRepository created task successfully!")
    
    # Test 2: SQLite Repository & Persistence
    test_db = "test_persistence.db"
    if os.path.exists(test_db):
        os.remove(test_db)
        
    sqlite_repo = SQLiteTaskRepository(db_file=test_db)
    sqlite_service = TaskService(repository=sqlite_repo)
    sqlite_repo.init_storage()
    
    task2 = sqlite_service.create_task("Test Persistent Task")
    task_id = task2["id"]
    assert task2["title"] == "Test Persistent Task"
    print(f"  [SUCCESS] SQLiteTaskRepository created task with ID {task_id}")
    
    # Simulate App / Server Restart with Persistent Storage
    print("  Simulating app restart by re-instantiating repository from storage...")
    restarted_repo = SQLiteTaskRepository(db_file=test_db)
    restarted_service = TaskService(repository=restarted_repo)
    
    fetched_task = restarted_service.get_task(task_id)
    assert fetched_task is not None
    assert fetched_task["title"] == "Test Persistent Task"
    print(f"  [PROVED] Task '{fetched_task['title']}' persisted across restart!")
    
    # Cleanup test db
    if os.path.exists(test_db):
        os.remove(test_db)
        
    # Test 3: PostgreSQL Repository Interface Check
    pg_repo = PostgresTaskRepository("postgresql://postgres:postgres@localhost:5432/tasks_db")
    pg_health = pg_repo.health_check()
    print(f"  [INFO] PostgresTaskRepository health check: {pg_health['status']}")
    
    print("  [SUCCESS] All repository layer tests passed clean!\n")

def test_fastapi_endpoints():
    print("==================================================")
    print("2. Testing FastAPI Route Logic & Service Binding")
    print("==================================================")
    from fastapi.testclient import TestClient
    from app.main import app
    
    client = TestClient(app)
    
    # Health check
    res_health = client.get("/health")
    assert res_health.status_code == 200
    print(f"  [SUCCESS] GET /health response: {res_health.json()}")
    
    # Get tasks
    res_get = client.get("/tasks")
    assert res_get.status_code == 200
    print(f"  [SUCCESS] GET /tasks returned {len(res_get.json())} tasks")
    
    # Create task
    res_post = client.post("/tasks", json={"title": "Automated Verification Task"})
    assert res_post.status_code == 201
    new_task = res_post.json()
    new_id = new_task["id"]
    print(f"  [SUCCESS] POST /tasks created task #{new_id}")
    
    # Update task
    res_put = client.put(f"/tasks/{new_id}", json={"done": True})
    assert res_put.status_code == 200
    assert res_put.json()["done"] is True
    print(f"  [SUCCESS] PUT /tasks/{new_id} updated done = True")
    
    # Delete task
    res_del = client.delete(f"/tasks/{new_id}")
    assert res_del.status_code == 204
    print(f"  [SUCCESS] DELETE /tasks/{new_id} returned 204 No Content")
    
    print("  [SUCCESS] All API endpoints verified!\n")

if __name__ == "__main__":
    test_repository_layering()
    test_fastapi_endpoints()
    print("==================================================")
    print("ALL VERIFICATIONS COMPLETED SUCCESSFULLY!")
    print("==================================================")
