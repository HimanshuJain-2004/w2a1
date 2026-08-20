import sqlite3
from typing import List, Dict, Any, Optional
from app.repositories.base import BaseTaskRepository

class SQLiteTaskRepository(BaseTaskRepository):
    """
    SQLite implementation of BaseTaskRepository.
    Used for local file-based persistence.
    """

    def __init__(self, db_file: str = "tasks.db"):
        self.db_file = db_file

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_dict(self, row: sqlite3.Row) -> Dict[str, Any]:
        task = dict(row)
        task["done"] = bool(task["done"])
        return task

    def init_storage(self) -> None:
        conn = self._get_connection()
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

    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks LIMIT ? OFFSET ?", (limit, offset))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(r) for r in rows]

    def get_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        if row is None:
            return None
        return self._row_to_dict(row)

    def create(self, title: str) -> Dict[str, Any]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (title, False))
        conn.commit()
        task_id = cursor.lastrowid
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row)

    def update(
        self, task_id: int, title: Optional[str] = None, done: Optional[bool] = None
    ) -> Optional[Dict[str, Any]]:
        if title is None and done is None:
            return self.get_by_id(task_id)

        updates = []
        params = []
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if done is not None:
            updates.append("done = ?")
            params.append(1 if done else 0)

        params.append(task_id)
        update_clause = ", ".join(updates)

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE tasks SET {update_clause} WHERE id = ?", tuple(params))
        if cursor.rowcount == 0:
            conn.close()
            return None
        conn.commit()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        conn.close()
        return self._row_to_dict(row)

    def delete(self, task_id: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def health_check(self) -> Dict[str, Any]:
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM tasks")
            count = cursor.fetchone()[0]
            conn.close()
            return {
                "status": "healthy",
                "type": "sqlite",
                "database_file": self.db_file,
                "task_count": count
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "type": "sqlite",
                "error": str(e)
            }
