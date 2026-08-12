from typing import List, Optional
import sqlite3
from fastapi import FastAPI, HTTPException, status
from models import Task, TaskCreate, TaskUpdate


app = FastAPI(title="Task Management API")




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
    global id_counter
    new_task = Task(id=id_counter, title=task_in.title, done=False)
    id_counter += 1
    db.append(new_task)
    return new_task



@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_in: TaskUpdate):
    for task in db:
        if task.id == task_id:
            if task_in.title is not None:
                task.title = task_in.title
            if task_in.done is not None:
                task.done = task_in.done
            return task
    raise HTTPException(status_code=404, detail="Task not found")




@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    for index, task in enumerate(db):
        if task.id == task_id:
            db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Task not found")