from typing import Optional
from pydantic import BaseModel


class TodoCreate(BaseModel):
    title: str
    category: str = "默认"
    priority: int = 2
    due_date: str = ""


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[int] = None
    due_date: Optional[str] = None
    done: Optional[bool] = None