from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import sqlite3

app = FastAPI()

DB_FILE = "tasks.db"


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done BOOLEAN NOT NULL CHECK (done IN (0, 1))
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM tasks")
    count = cursor.fetchone()[0]

    if count == 0:
        example_tasks = [
            ("Buy milk", False),
            ("Do W3 assignment", False),
            ("Learn SQL", False)
        ]
        cursor.executemany("INSERT INTO tasks (title, done) VALUES (?, ?)", example_tasks)
        conn.commit()

    conn.close()


# Run the setup function immediately when the file loads
init_db()


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row) -> dict:
    task = dict(row)
    task["done"] = bool(task["done"])
    return task


# --- Our Models ---
class TaskInput(BaseModel):
    title: str = ""


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None


# --- Stage 1 & 2: Root, Health, Read ---
@app.get("/")
def read_root():
    return {"name": "Task API", "version": "1.0", "endpoints": ["/tasks"]}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/tasks")
def get_tasks(limit: int = 100, offset: int = 0):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks LIMIT ? OFFSET ?", (limit, offset))
    rows = cursor.fetchall()
    conn.close()

    return [row_to_dict(row) for row in rows]


@app.get("/tasks/{id}")
def get_task(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (id,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

    return row_to_dict(row)


# --- Stage 3: Create ---
@app.post("/tasks")
def create_task(task_input: TaskInput):
    if not task_input.title.strip():
        return JSONResponse(status_code=400, content={"error": "Title is missing or empty"})

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (task_input.title, False),
    )
    conn.commit()
    task_id = cursor.lastrowid
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()

    return JSONResponse(status_code=201, content=row_to_dict(row))


# --- Stage 4: Update & Delete ---
@app.put("/tasks/{id}")
def update_task(id: int, task_update: TaskUpdate):
    if task_update.title is None and task_update.done is None:
        return JSONResponse(status_code=400, content={"error": "Request body cannot be empty"})

    if task_update.title is not None and not task_update.title.strip():
        return JSONResponse(status_code=400, content={"error": "Title cannot be empty"})

    updates = []
    params = []

    if task_update.title is not None:
        updates.append("title = ?")
        params.append(task_update.title)
    if task_update.done is not None:
        updates.append("done = ?")
        params.append(task_update.done)

    params.append(id)
    update_clause = ", ".join(updates)

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE tasks SET {update_clause} WHERE id = ?", tuple(params))

    if cursor.rowcount == 0:
        conn.close()
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

    conn.commit()
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (id,))
    row = cursor.fetchone()
    conn.close()

    return row_to_dict(row)


@app.delete("/tasks/{id}")
def delete_task(id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (id,))

    if cursor.rowcount == 0:
        conn.close()
        return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

    conn.commit()
    conn.close()
    return Response(status_code=204)
