from typing import List, Optional
import sqlite3
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from models import Task, TaskCreate, TaskUpdate


def init_db():
    db_exists = os.path.exists("tasks.db")
    with sqlite3.connect("tasks.db") as conn:
        if not db_exists:
            with open("migration.sql", "r") as f:
                script = f.read()
            conn.executescript(script)
            conn.commit()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Task Management API", lifespan=lifespan)




@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}

@app.get("/health")
def healthcheck():
    return {"status": "healthy"}


@app.get("/tasks/stats")
def get_task_stats():
    total = len(db)
    done_count = sum(1 for task in db if task.done)
    undone_count = total - done_count
    return {
        "total_tasks": total,
        "completed_tasks": done_count,
        "pending_tasks": undone_count
    }



@app.get("/tasks/search", response_model=List[Task])
def search_tasks(q: str):
    return [task for task in db if q.lower() in task.title.lower()]




@app.get("/tasks/filter", response_model=List[Task])
def filter_tasks(done: bool):
    return [task for task in db if task.done == done]





@app.get("/tasks", response_model=List[Task])
def get_all_tasks():
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks")
        rows = cursor.fetchall()
        return [Task(id=row["id"], title=row["title"], done=bool(row["done"])) for row in rows]



@app.get("/tasks/{task_id}", response_model=Task)
def get_task_by_id(task_id: int):
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            return Task(id=row["id"], title=row["title"], done=bool(row["done"]))
    raise HTTPException(status_code=404, detail="Task not found")



@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_in: TaskCreate):
    with sqlite3.connect("tasks.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (task_in.title, 0)
        )
        conn.commit()
        new_id = cursor.lastrowid
        return Task(id=new_id, title=task_in.title, done=False)



@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskUpdate):
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Task not found")
            
        new_title = task_in.title if task_in.title is not None else row["title"]
        new_done = task_in.done if task_in.done is not None else bool(row["done"])
        
        cursor.execute(
            "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
            (new_title, int(new_done), task_id)
        )
        conn.commit()
        return Task(id=task_id, title=new_title, done=new_done)




@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    with sqlite3.connect("tasks.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Task not found")
            
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return