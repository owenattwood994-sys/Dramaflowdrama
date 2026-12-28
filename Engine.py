
import json
import os
import sqlite3
import urllib.request
import urllib.error

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")
DATABASE_PATH = os.getenv("DRAMAFLOW_DATABASE", "dramaflow.db")


app = FastAPI(
    title="DRAMAFLOW AI Engine",
    description="Private local AI drama production engine",
    version="0.4.0"
)


# DATABASE

def initialise_database():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS characters (
                id TEXT PRIMARY KEY,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


initialise_database()


# REQUEST MODELS

class JobType(str, Enum):
    story = "story"
    character = "character"
    image = "image"
    video = "video"
    voice = "voice"


class JobRequest(BaseModel):
    type: JobType
    prompt: str = Field(min_length=1, max_length=10000)
    project_id: Optional[str] = None


class StoryRequest(BaseModel):
    idea: str = Field(min_length=12, max_length=10000)
    visual_style: str = "Realistic cinematic"
    duration_seconds: int = Field(default=60, ge=30, le=300)
    voice_style: str = "Dramatic narrator"


class CharacterRequest(BaseModel):
    story_idea: str = Field(min_length=12, max_length=5000)
    character_role: str = "Main character"
    visual_style: str = "Realistic cinematic"


# TEMPORARY JOB STORAGE

jobs = {}


# OLLAMA CONNECTION

def ask_ollama(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are DRAMAFLOW AI, an expert drama series "
                    "writer and film production assistant. "
                    "Create original, detailed, cinematic stories. "
                    "Maintain character identity and continuity."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }

    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["message"]["content"]

    except urllib.error.URLError as error:
        raise HTTPException(
            status_code=503,
            detail=f"Cannot connect to Ollama: {error}"
        )

    except (KeyError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an invalid response."
        )


# HOME AND HEALTH

@app.get("/")
def home():
    return {
        "name": "DRAMAFLOW AI Engine",
        "status": "online",
        "version": "0.4.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/status")
def engine_status():
    try:
        request = urllib.request.Request(
            f"{OLLAMA_URL}/api/tags"
        )

        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))

        models = [
            model["name"]
            for model in data.get("models", [])
        ]

        return {
            "engine": "DRAMAFLOW AI",
            "status": "ready",
            "ollama_connected": True,
            "selected_model": OLLAMA_MODEL,
            "installed_models": models
        }

    except Exception:
        return {
            "engine": "DRAMAFLOW AI",
            "status": "waiting",
            "ollama_connected": False,
            "selected_model": OLLAMA_MODEL,
            "message": "Start Ollama on the PC to connect."
        }


# CAPABILITIES

@app.get("/api/capabilities")
def get_capabilities():
    return {
        "engine": "DRAMAFLOW AI",
        "version": "0.4.0",
        "features": {
            "story_generation": True,
            "character_generation": True,
            "character_storage": True,
            "image_generation": False,
            "video_generation": False,
            "voice_generation": False
        },
        "providers": {
            "language_model": "Ollama",
            "database": "SQLite",
            "image": "ComfyUI (planned)",
            "video": "Local video models (planned)",
            "voice": "Local TTS (planned)"
        }
    }


# STORY GENERATION

@app.post("/api/generate/story")
def generate_story(request: StoryRequest):

    prompt = f"""
Create an original, highly engaging AI drama episode.

STORY IDEA:
{request.idea}

VISUAL STYLE:
{request.visual_style}

EPISODE LENGTH:
{request.duration_seconds} seconds.

VOICE STYLE:
{request.voice_style}

Create:
1. An attention-grabbing episode title.
2. A compelling opening hook.
3. A detailed story summary.
4. Important characters and relationships.
5. Cinematic scenes with timestamps.
6. Detailed visual prompts for every scene.
7. Natural dialogue and narration.
8. Sound and atmosphere descriptions.
9. Consistent character appearances.
10. A powerful cliffhanger.

Make the story original, emotional and cinematic.
"""

    result = ask_ollama(prompt)

    return {
        "status": "completed",
        "model": OLLAMA_MODEL,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "story": result
    }


# CHARACTER GENERATION

@app.post("/api/generate/character")
def generate_character(request: CharacterRequest):

    prompt = f"""
You are DRAMAFLOW AI's professional character designer.

STORY:
{request.story_idea}

CHARACTER ROLE:
{request.character_role}

VISUAL STYLE:
{request.visual_style}

Create an original character including:

1. Full name and age.
2. Physical appearance and facial features.
3. Hair, clothing and distinguishing details.
4. Personality and behaviour.
5. Backstory and motivations.
6. Strengths and weaknesses.
7. Relationships.
8. Voice and speaking style.
9. Detailed image-generation prompt.
10. Character continuity notes.

Keep the character memorable and original.
"""

    result = ask_ollama(prompt)

    return {
        "status": "completed",
        "model": OLLAMA_MODEL,
        "character": result
    }


# PERMANENT CHARACTER STORAGE

@app.post("/api/characters/save")
def save_character(character: dict):

    character_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            connection.execute(
                """
                INSERT INTO characters (id, details, created_at)
                VALUES (?, ?, ?)
                """,
                (
                    character_id,
                    json.dumps(character),
                    created_at
                )
            )

    except sqlite3.Error:
        raise HTTPException(
            status_code=500,
            detail="Could not save character."
        )

    return {
        "status": "saved",
        "character": {
            "id": character_id,
            "details": character,
            "created_at": created_at
        }
    }


@app.get("/api/characters")
def list_characters():

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            "SELECT * FROM characters ORDER BY created_at DESC"
        ).fetchall()

    return [
        {
            "id": row["id"],
            "details": json.loads(row["details"]),
            "created_at": row["created_at"]
        }
        for row in rows
    ]


@app.get("/api/characters/{character_id}")
def get_character(character_id: str):

    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            "SELECT * FROM characters WHERE id = ?",
            (character_id,)
        ).fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Character not found"
        )

    return {
        "id": row["id"],
        "details": json.loads(row["details"]),
        "created_at": row["created_at"]
    }


# JOB MANAGEMENT

@app.post("/api/jobs")
def create_job(request: JobRequest):

    job_id = str(uuid4())

    job = {
        "id": job_id,
        "type": request.type.value,
        "prompt": request.prompt,
        "project_id": request.project_id,
        "status": "waiting_for_model",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "message": "Job received."
    }

    jobs[job_id] = job
    return job


@app.get("/api/jobs")
def list_jobs():
    return list(jobs.values())


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):

    if job_id not in jobs:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return jobs[job_id]
