from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, ConfigDict

# 1.Database Configuration
DATABASE_URL = "sqlite:///./tasks.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2.SQLAlchemy model
class TaskTable(base):
    __tablename__="tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String)
    completed = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

# 3. pydantic models
class Taskbase(BaseModel):
    title: str
    description: str
    completed: bool = False
class TaskResponse(Taskbase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# 4. FastAPI App
app = FastAPI()

# 5. DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 6.API Endpoints
@app.post("/tasks/", response_model=TaskResponse)
def create_task(task: Taskbase, db: Session = Depends(get_db)):
    db_task = TaskTable(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks/{task_id}",response_model=TaskResponse)
def read_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(TaskTable).filter(TaskTable.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

