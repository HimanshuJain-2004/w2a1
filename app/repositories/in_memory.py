from typing import List, Dict, Any, Optional
from app.repositories.base import BaseTaskRepository

class InMemoryTaskRepository(BaseTaskRepository):
    """
    In-Memory implementation of BaseTaskRepository.
    Useful for isolated unit tests and demonstrating storage swapping.
    """

    def __init__(self):
        self._tasks: Dict[int, Dict[str, Any]] = {}
        self._id_counter = 1

    def init_storage(self) -> None:
        if not self._tasks:
            example_tasks = [
                ("Buy milk", False),
                ("Do W3 assignment", False),
                ("Learn SQL", False)
            ]
            for title, done in example_tasks:
                self._tasks[self._id_counter] = {
                    "id": self._id_counter,
                    "title": title,
                    "done": done
                }
                self._id_counter += 1

    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        all_items = list(self._tasks.values())
        return all_items[offset : offset + limit]

    def get_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        return self._tasks.get(task_id)

    def create(self, title: str) -> Dict[str, Any]:
        task_id = self._id_counter
        self._id_counter += 1
        new_task = {
            "id": task_id,
            "title": title,
            "done": False
        }
        self._tasks[task_id] = new_task
        return new_task

    def update(
        self, task_id: int, title: Optional[str] = None, done: Optional[bool] = None
    ) -> Optional[Dict[str, Any]]:
        if task_id not in self._tasks:
            return None
        task = self._tasks[task_id]
        if title is not None:
            task["title"] = title
        if done is not None:
            task["done"] = done
        return task

    def delete(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def health_check(self) -> Dict[str, Any]:
        return {
            "status": "healthy",
            "type": "in_memory",
            "task_count": len(self._tasks)
        }
