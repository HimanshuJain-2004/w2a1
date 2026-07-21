from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

# --- Our In-Memory "Database" ---
tasks = [
    {"id": 1, "title": "Buy groceries", "done": False},
    {"id": 2, "title": "Learn FastAPI", "done": True},
    {"id": 3, "title": "Feed the cat", "done": False}
]

# (Your existing Stage 1 endpoints...)
@app.get("/")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health")
def health_check():
    return {"status": "ok"}

# --- Stage 2 Endpoints ---

# 1. List all tasks
@app.get("/tasks")
def get_tasks():
    return tasks

# 2. Get a single task
@app.get("/tasks/{id}")
def get_task(id: int):
    # Loop through our list to find the matching ID
    for task in tasks:
        if task["id"] == id:
            return task
            
    # If the loop finishes and we didn't find it, return a 404 error
    return JSONResponse(
        status_code=404, 
        content={"error": f"Task {id} not found"}
    )