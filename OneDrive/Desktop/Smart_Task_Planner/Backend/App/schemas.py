from pydantic import BaseModel
from typing import List, Optional

class GoalInput(BaseModel):
    goal: str

class Task(BaseModel):
    id: int
    name: str
    duration_days: int
    depends_on: List[int]
    start_day: int
    end_day: int

class TaskPlan(BaseModel):
    goal: str
    timeline: Optional[str]
    tasks: List[Task]
    error: Optional[str] = None
