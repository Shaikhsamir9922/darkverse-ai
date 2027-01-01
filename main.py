
import sqlite3
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="DARKVERSE AI",
    description="Autonomous Cinematic Production Studio",
    version="1.0.0"
)

DATABASE = "darkverse.db"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                story TEXT NOT NULL,
                language TEXT NOT NULL,
                duration INTEGER NOT NULL,
                status TEXT NOT NULL,
                progress INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


initialize_database()


class FilmRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    story: str = Field(min_length=50)
    language: str = "Hindi"
    duration: int = Field(default=60, ge=1, le=180)


@app.get("/")
def home():
    return {
        "app": "DARKVERSE AI",
        "message": "Your AI Film Studio is online",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/projects")
def create_project(request: FilmRequest):

    project_id = uuid.uuid4().hex[:12]

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_db() as db:
        db.execute("""
            INSERT INTO projects
            (id, title, story, language, duration,
             status, progress, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id,
            request.title,
            request.story,
            request.language,
            request.duration,
            "submitted",
            0,
            created_at
        ))

    return {
        "success": True,
        "project_id": project_id,
        "status": "submitted",
        "message": "Film project created successfully"
    }


@app.get("/api/projects")
def list_projects():

    with get_db() as db:
        rows = db.execute("""
            SELECT id, title, language, duration,
                   status, progress, created_at
            FROM projects
            ORDER BY created_at DESC
        """).fetchall()

    return {
        "total": len(rows),
        "projects": [dict(row) for row in rows]
    }


@app.get("/api/projects/{project_id}")
def get_project(project_id: str):

    with get_db() as db:
        row = db.execute("""
            SELECT * FROM projects WHERE id = ?
        """, (project_id,)).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return dict(row)
