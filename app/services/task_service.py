from typing import List, Dict, Any, Optional
from app.repositories.base import BaseTaskRepository

class TaskService:
    """
    Business Logic Layer for Tasks.
    Communicates purely with the BaseTaskRepository interface.
    Contains validation, business rules, and error handling.
    """

    def __init__(self, repository: BaseTaskRepository):
        self.repository = repository

    def list_tasks(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        if limit < 1:
            limit = 1
        if offset < 0:
            offset = 0
        return self.repository.get_all(limit=limit, offset=offset)

    def get_task(self, task_id: int) -> Optional[Dict[str, Any]]:
        return self.repository.get_by_id(task_id)

    def create_task(self, title: str) -> Dict[str, Any]:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("Title is missing or empty")
        return self.repository.create(title=cleaned_title)

    def update_task(
        self, task_id: int, title: Optional[str] = None, done: Optional[bool] = None
    ) -> Optional[Dict[str, Any]]:
        if title is None and done is None:
            raise ValueError("Request body cannot be empty")

        if title is not None:
            cleaned_title = title.strip()
            if not cleaned_title:
                raise ValueError("Title cannot be empty")
            title = cleaned_title

        return self.repository.update(task_id=task_id, title=title, done=done)

    def delete_task(self, task_id: int) -> bool:
        return self.repository.delete(task_id)

    def get_health(self) -> Dict[str, Any]:
        return self.repository.health_check()
