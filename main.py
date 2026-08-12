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
    with sqlite3.connect("tasks.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM tasks")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE done = 1")
        done_count = cursor.fetchone()[0]
        undone_count = total - done_count
        return {
            "total_tasks": total,
            "completed_tasks": done_count,
            "pending_tasks": undone_count
        }



@app.get("/tasks/search", response_model=List[Task])
def search_tasks(q: str):
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE title LIKE ?", ('%' + q + '%',))
        rows = cursor.fetchall()
        return [Task(id=row["id"], title=row["title"], done=bool(row["done"]), created_at=row["created_at"], updated_at=row["updated_at"]) for row in rows]




@app.get("/tasks/filter", response_model=List[Task])
def filter_tasks(done: bool):
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE done = ?", (int(done),))
        rows = cursor.fetchall()
        return [Task(id=row["id"], title=row["title"], done=bool(row["done"]), created_at=row["created_at"], updated_at=row["updated_at"]) for row in rows]





@app.get("/tasks", response_model=List[Task])
def get_all_tasks():
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks")
        rows = cursor.fetchall()
        return [Task(id=row["id"], title=row["title"], done=bool(row["done"]), created_at=row["created_at"], updated_at=row["updated_at"]) for row in rows]



@app.get("/tasks/{task_id}", response_model=Task)
def get_task_by_id(task_id: int):
    with sqlite3.connect("tasks.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            return Task(id=row["id"], title=row["title"], done=bool(row["done"]), created_at=row["created_at"], updated_at=row["updated_at"])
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
        cursor.execute("SELECT created_at, updated_at FROM tasks WHERE id = ?", (new_id,))
        row = cursor.fetchone()
        return Task(id=new_id, title=task_in.title, done=False, created_at=row[0], updated_at=row[1])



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
        created_at = row["created_at"]
        
        cursor.execute(
            "UPDATE tasks SET title = ?, done = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (new_title, int(new_done), task_id)
        )
        conn.commit()
        
        cursor.execute("SELECT updated_at FROM tasks WHERE id = ?", (task_id,))
        updated_at = cursor.fetchone()[0]
        
        return Task(id=task_id, title=new_title, done=new_done, created_at=created_at, updated_at=updated_at)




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