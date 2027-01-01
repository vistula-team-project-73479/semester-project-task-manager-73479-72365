from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.database import get_connection, init_db

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Vistula Task Manager API",
    description="REST API for the Team Project IT semester project (73479 & 72365).",
    version="1.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field(default="", max_length=500)
    priority: Literal["low", "medium", "high"] = "medium"


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    description: Optional[str] = Field(default=None, max_length=500)
    priority: Optional[Literal["low", "medium", "high"]] = None
    completed: Optional[bool] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    completed: bool
    created_at: str


def serialize_task(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "priority": row["priority"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/stats")
def task_stats():
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(completed), 0) AS completed
            FROM tasks
            """
        ).fetchone()
    total = row["total"]
    completed = row["completed"]
    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
    }


@app.get("/api/tasks", response_model=list[TaskResponse])
def list_tasks(
    completed: Optional[bool] = None,
    priority: Optional[Literal["low", "medium", "high"]] = None,
    q: Optional[str] = None,
):
    query = "SELECT * FROM tasks WHERE 1=1"
    params: list = []

    if completed is not None:
        query += " AND completed = ?"
        params.append(int(completed))

    if priority is not None:
        query += " AND priority = ?"
        params.append(priority)

    if q is not None and q.strip():
        query += " AND (LOWER(title) LIKE ? OR LOWER(description) LIKE ?)"
        pattern = f"%{q.strip().lower()}%"
        params.extend([pattern, pattern])

    query += " ORDER BY id DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [serialize_task(row) for row in rows]


@app.get("/api/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return serialize_task(row)


@app.post("/api/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    title = task.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")

    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO tasks (title, description, priority, completed, created_at)
            VALUES (?, ?, ?, 0, ?)
            """,
            (title, task.description.strip(), task.priority, created_at),
        )
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return serialize_task(row)


@app.put("/api/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, payload: TaskUpdate):
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Task not found")

        title = payload.title.strip() if payload.title is not None else existing["title"]
        if not title:
            raise HTTPException(status_code=400, detail="Title cannot be empty")

        description = (
            payload.description.strip()
            if payload.description is not None
            else existing["description"]
        )
        priority = (
            payload.priority if payload.priority is not None else existing["priority"]
        )
        completed = (
            int(payload.completed)
            if payload.completed is not None
            else existing["completed"]
        )

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, priority = ?, completed = ?
            WHERE id = ?
            """,
            (title, description, priority, completed, task_id),
        )
        updated = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
    return serialize_task(updated)


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": True, "id": task_id}


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def serve_frontend():
    return FileResponse(FRONTEND_DIR / "index.html")
