# Task API - Assignment 2: Database Persistence

We added data persistence by connecting the application to a **SQLite database**.

## Why SQLite?
- **Single File**: The entire database is stored in one local file.
- **Zero Setup**: No need to install or configure a separate database server.
- **Survives Restarts**: Data persists across application restarts, ensuring we don't lose our tasks.

## Database Location
The database lives in a file named `tasks.db` in the root directory. It is created automatically and is usually `.gitignore`d. This ensures that the file isn't pushed to source control, meaning every new clone starts fresh and clean.

## How to Run
To start the FastAPI project locally with live-reloading:
```bash
uvicorn main:app --reload
```

## Database Screenshot
Here is a view of the database open in DB Browser:
* ![DB Browser Screenshot](screenshot/screen.png)

## Example SQL Query (Stage 4)
Here is an example query used to insert a new task:
```sql
INSERT INTO tasks (title, done) VALUES ('Connect API to SQLite', 1);
```
