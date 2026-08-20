from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class TaskInput(BaseModel):
    title: str = Field(default="", description="The title of the task")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, description="Updated title of the task")
    done: Optional[bool] = Field(default=None, description="Updated completion status of the task")

class TaskResponse(BaseModel):
    id: int
    title: str
    done: bool

class HealthResponse(BaseModel):
    status: str
    repository_type: str
    database: Dict[str, Any]
    redis: Dict[str, Any]
