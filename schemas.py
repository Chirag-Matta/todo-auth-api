from pydantic import BaseModel
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    password: str
    
class User(BaseModel):
    id : int
    username: str
    created_at: str   # ISO format date-time string 
    
    class Config:
        orm_mode = True
        
        
class TaskBase(BaseModel):
    id : int
    title : str
    description : Optional[str] = ""
    status : Optional[str] = "pending"  # pending, completed, etc.
    owner_id : int
    
class TaskCreate(BaseModel):
    pass # Inherits title and description
    
    
class TaskUpdate(TaskBase):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    
class Task(TaskBase):
    id: int
    status: str
    owner_id: int
    
    class Config:
        orm_mode = True