from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseTaskRepository(ABC):
    """
    Abstract Base Class defining the Repository interface for Task storage.
    Any concrete storage engine (InMemory, SQLite, PostgreSQL) MUST implement
    this contract.
    """

    @abstractmethod
    def init_storage(self) -> None:
        """Initialize database schema, tables, or seed data."""
        pass

    @abstractmethod
    def get_all(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Retrieve paginated list of tasks."""
        pass

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Fetch a single task by ID."""
        pass

    @abstractmethod
    def create(self, title: str) -> Dict[str, Any]:
        """Create a new task with given title."""
        pass

    @abstractmethod
    def update(
        self, task_id: int, title: Optional[str] = None, done: Optional[bool] = None
    ) -> Optional[Dict[str, Any]]:
        """Update an existing task's title and/or done state."""
        pass

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        """Delete a task by ID. Returns True if deleted, False if not found."""
        pass

    @abstractmethod
    def health_check(self) -> Dict[str, Any]:
        """Check connection status and health of the underlying storage engine."""
        pass
