"""To-Do REST API with FastAPI + SQLite.

Install:  pip install fastapi uvicorn
Run:      uvicorn fastapi_todo_api:app --reload
Docs:     http://127.0.0.1:8000/docs   (Swagger UI to test every endpoint)

Endpoints:
  POST   /todos          create a task
  GET    /todos          list tasks (optional ?completed=true/false)
  GET    /todos/{id}     get one task
  PUT    /todos/{id}     update a task
  DELETE /todos/{id}     delete a task
"""
import sqlite3
from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

DB_FILE = "todos.db"

app = FastAPI(title="To-Do API", version="1.0.0",
              description="Simple CRUD REST API built with FastAPI and SQLite.")


# ---------- Database helpers ----------
def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)


init_db()


# ---------- Schemas (Pydantic validation) ----------
class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field("", max_length=500)
    completed: bool = False


class Todo(TodoCreate):
    id: int


def row_to_todo(row) -> Todo:
    return Todo(id=row["id"], title=row["title"],
                description=row["description"], completed=bool(row["completed"]))


# ---------- Routes ----------
@app.get("/")
def root():
    return {"message": "To-Do API is running. Visit /docs for Swagger UI."}


@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
            (todo.title, todo.description, int(todo.completed)),
        )
        new_id = cur.lastrowid
    return Todo(id=new_id, **todo.model_dump())


@app.get("/todos", response_model=List[Todo])
def list_todos(completed: Optional[bool] = None):
    query, params = "SELECT * FROM todos", ()
    if completed is not None:
        query += " WHERE completed = ?"
        params = (int(completed),)
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    return [row_to_todo(r) for r in rows]


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return row_to_todo(row)


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo: TodoCreate):
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
            (todo.title, todo.description, int(todo.completed), todo_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")
    return Todo(id=todo_id, **todo.model_dump())


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")
