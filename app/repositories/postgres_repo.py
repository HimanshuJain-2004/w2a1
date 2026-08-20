import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any, Optional
import socket
import os
from urllib.parse import urlparse
from app.repositories.base import BaseTaskRepository

class PostgresTaskRepository(BaseTaskRepository):
    """
    PostgreSQL implementation of BaseTaskRepository.
    Communicates with PostgreSQL server running in Docker or host.
    """

    def __init__(self, database_url: str):
        self.database_url = database_url

    def _is_host_reachable(self, host: str, port: int, timeout: float = 0.3) -> bool:
        # If host is container alias 'db' and we are running outside docker on Windows/Host, check localhost instead
        if host == "db" and not os.path.exists("/.dockerenv"):
            host = "localhost"
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except (socket.timeout, socket.error, OSError):
            return False

    def _get_connection(self):
        """
        Attempt connection using configured DATABASE_URL with fast socket reachability check.
        Fallback from container hostname 'db' to 'localhost' if running outside Docker container.
        """
        parsed = urlparse(self.database_url)
        host = parsed.hostname or "db"
        port = parsed.port or 5432

        target_url = self.database_url
        if host == "db" and not os.path.exists("/.dockerenv"):
            target_url = self.database_url.replace("@db:", "@localhost:")
            host = "localhost"

        if not self._is_host_reachable(host, port, timeout=0.3):
            raise psycopg2.OperationalError(f"PostgreSQL host '{host}:{port}' is unreachable")

        return psycopg2.connect(target_url, cursor_factory=RealDictCursor, connect_timeout=1)

    def init_storage(self) -> None:
        """
        Creates table and indexes if they do not exist, and inserts default seed data.
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        done BOOLEAN NOT NULL DEFAULT FALSE,
                        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    );
                    CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title);
                    CREATE INDEX IF NOT EXISTS idx_tasks_done ON tasks(done);
                """)
                cursor.execute("SELECT COUNT(*) as count FROM tasks;")
                row = cursor.fetchone()
                count = row["count"] if row else 0
                if count == 0:
                    example_tasks = [
                        ("Buy milk", False),
                        ("Do W3 assignment", False),
                        ("Learn SQL", False),
                        ("Master Docker Compose", True),
                        ("Connect PostgreSQL Repository", True)
                    ]
                    cursor.executemany(
                        "INSERT INTO tasks (title, done) VALUES (%s, %s);",
                        example_tasks
                    )
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[PostgresTaskRepository] Init warning: {e}")

    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        conn = self._get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, done FROM tasks ORDER BY id ASC LIMIT %s OFFSET %s;",
                (limit, offset)
            )
            rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        conn = self._get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, done FROM tasks WHERE id = %s;",
                (task_id,)
            )
            row = cursor.fetchone()
        conn.close()
        if row is None:
            return None
        return dict(row)

    def create(self, title: str) -> Dict[str, Any]:
        conn = self._get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id, title, done;",
                (title, False)
            )
            row = cursor.fetchone()
        conn.commit()
        conn.close()
        return dict(row)

    def update(
        self, task_id: int, title: Optional[str] = None, done: Optional[bool] = None
    ) -> Optional[Dict[str, Any]]:
        if title is None and done is None:
            return self.get_by_id(task_id)

        updates = []
        params = []
        if title is not None:
            updates.append("title = %s")
            params.append(title)
        if done is not None:
            updates.append("done = %s")
            params.append(done)

        params.append(task_id)
        update_clause = ", ".join(updates)

        conn = self._get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                f"UPDATE tasks SET {update_clause} WHERE id = %s RETURNING id, title, done;",
                tuple(params)
            )
            row = cursor.fetchone()
        conn.commit()
        conn.close()
        if row is None:
            return None
        return dict(row)

    def delete(self, task_id: int) -> bool:
        conn = self._get_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE id = %s;", (task_id,))
            deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def health_check(self) -> Dict[str, Any]:
        try:
            conn = self._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM tasks;")
                row = cursor.fetchone()
                count = row["count"] if row else 0
            conn.close()
            return {
                "status": "healthy",
                "type": "postgres",
                "task_count": count
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "type": "postgres",
                "error": str(e)
            }
