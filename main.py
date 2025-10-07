from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database import init_db, get_db
from models import User, Task
from schemas import UserCreate, User, TaskCreate, TaskUpdate, Task
from auth import get_password_hash, verify_password, create_access_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm


init_db()

app = FastAPI()

# --- User Routes ---
@app.post("/api/users/signup", response_model=UserCreate)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == user.username).first()
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(user.password)
    db_user = User(username=user.username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/api/users/login")
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == form_data.username).first()
    
    if not db_user or not verify_password(form_data.password, db_user.password_hash):
        raise HTTPException(status_code=400, 
                            detail="Incorrect username or password", 
                            headers={"WWW-Authenticate": "Bearer"})

    access_token = create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# --- Task Routes ---
# Create Task
@app.post("/api/tasks", response_model=Task)
def create_task(task: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_task = Task(**task.dict(),owner_id=current_user.id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/api/tasks", response_model=List[Task])
def get_all_tasks(status: Optional[str] = None, task: List[Task] = [] , db : Session = Depends(get_db), current_user = Depends(get_current_user)):
    db_query = db.query(Task).filter(Task.owner_id == current_user.id)
    
    if status:
        db_query = db_query.filter(Task.status == status)
    tasks = tasks.all()
    return tasks

@app.get("/api/tasks/{task_id}", response_model=Task)
def get_task_by_id(task_id:int , db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id , Task.owner_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or user unauthorized")
    return task

@app.put("/api/tasks/{task_id}", response_model=Task)
def update_task(task_id:int , updated_task: TaskUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id , Task.owner_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or user unauthorized")
    for key, value in vars(updated_task).items():
        if value is not None:
            setattr(task, key, value)
            
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
    
@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id, Task.owner_id == current_user.id).first()
    
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found or user unauthorized")

    db.delete(db_task)
    db.commit()
    return # Returns 204 No Content