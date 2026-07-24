from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional # <-- NEW IMPORT

app = FastAPI()

# --- Our Models ---
class TaskInput(BaseModel):
    title: str = ""

# NEW: Update model where fields are optional
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

# --- Our In-Memory "Database" ---
tasks = [
    {"id": 1, "title": "Buy groceries", "done": False},
    {"id": 2, "title": "Learn FastAPI", "done": True},
    {"id": 3, "title": "Feed the cat", "done": False}
]

# --- Stage 1 & 2: Root, Health, Read ---
@app.get("/")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/tasks")
def get_tasks():
    """Returns the full list of tasks."""
    return tasks
@app.get("/tasks/{id}")
def get_task(id: int):
    for task in tasks:
        if task["id"] == id:
            return task
    return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

# --- Stage 3: Create ---
@app.post("/tasks")
def create_task(task_input: TaskInput):
    if not task_input.title.strip():
        return JSONResponse(status_code=400, content={"error": "Title is missing or empty"})
    
    next_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {"id": next_id, "title": task_input.title, "done": False}
    tasks.append(new_task)
    
    return JSONResponse(status_code=201, content=new_task)

# --- Stage 4: Update & Delete ---

@app.put("/tasks/{id}")
def update_task(id: int, task_update: TaskUpdate):
    # 1. Validation (Empty body check)
    if task_update.title is None and task_update.done is None:
        return JSONResponse(status_code=400, content={"error": "Request body cannot be empty"})
    
    # 2. Validation (Empty title check)
    if task_update.title is not None and not task_update.title.strip():
        return JSONResponse(status_code=400, content={"error": "Title cannot be empty"})
        
    # 3. Find and Update
    for task in tasks:
        if task["id"] == id:
            if task_update.title is not None:
                task["title"] = task_update.title
            if task_update.done is not None:
                task["done"] = task_update.done
            return task # Returns 200 OK automatically
            
    return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

@app.delete("/tasks/{id}")
def delete_task(id: int):
    # Enumerate gives us the index (i) and the task so we can delete it from the list
    for i, task in enumerate(tasks):
        if task["id"] == id:
            del tasks[i]
            return Response(status_code=204) # 204 No Content
            
    return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})