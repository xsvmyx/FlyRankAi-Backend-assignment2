from pydantic import BaseModel
from typing import Optional

from datetime import datetime

class Task(BaseModel):
    id: int
    title: str
    done: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None
