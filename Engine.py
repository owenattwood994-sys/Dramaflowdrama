
import json
import os
import urllib.request
import urllib.error
import sqlite3

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

app = FastAPI(
    title="DRAMAFLOW AI Engine",
    description="Private local AI drama production engine",
    version="0.2.0"
)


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


jobs = {}


def ask_ollama(prompt: str) -> str:
    """Send a prompt to the local Ollama model."""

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


@app.get("/")
def home():
    return {
        "name": "DRAMAFLOW AI Engine",
        "status": "online",
        "version": "0.2.0"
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

Create the following:

1. An attention-grabbing episode title.
2. A compelling opening hook.
3. A detailed story summary.
4. A list of important characters, including their
   appearance, personality and relationships.
5. A sequence of cinematic scenes with timestamps.
6. Detailed visual prompts for every scene.
7. Natural dialogue and narration where appropriate.
8. Sound and atmosphere descriptions.
9. Consistent character appearances throughout.
10. A powerful cliffhanger that encourages viewers
    to watch the next episode.

Make the story original, emotionally engaging,
cinematic and suitable for a drama series.

Do not rush the storytelling. Make every scene
contribute to the episode.
"""

    result = ask_ollama(prompt)

    return {
        "status": "completed",
        "model": OLLAMA_MODEL,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "story": result
    }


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
    @app.get("/api/capabilities")
def get_capabilities():
    return {
        "engine": "DRAMAFLOW AI",
        "version": "0.3.0",
        "features": {
            "story_generation": True,
            "character_generation": True,
            "image_generation": False,
            "video_generation": False,
            "voice_generation": False
        },
        "providers": {
            "language_model": "Ollama",
            "image": "ComfyUI (planned)",
            "video": "Local video models (planned)",
            "voice": "Local TTS (planned)"
        },
        "message": "Local AI engine configuration ready."
    }
    class CharacterRequest(BaseModel):
    story_idea: str = Field(min_length=12, max_length=5000)
    character_role: str = "Main character"
    visual_style: str = "Realistic cinematic"


@app.post("/api/generate/character")
def generate_character(request: CharacterRequest):

    prompt = f"""
You are DRAMAFLOW AI's professional character designer.

Create a detailed original character for this drama.

STORY:
{request.story_idea}

CHARACTER ROLE:
{request.character_role}

VISUAL STYLE:
{request.visual_style}

Include:
1. Full name and age.
2. Physical appearance and facial features.
3. Hair, clothing and distinguishing details.
4. Personality and behaviour.
5. Backstory and motivations.
6. Strengths and weaknesses.
7. Relationships.
8. Voice and speaking style.
9. A detailed image-generation prompt.
10. Character continuity notes to keep their appearance
    identical across future scenes and episodes.

Make the character memorable and original.
"""

    result = ask_ollama(prompt)

    return {
        "status": "completed",
        "model": OLLAMA_MODEL,
        "character": result
    }
    character_memory = {}


@app.post("/api/characters/save")
def save_character(character: dict):
    character_id = str(uuid4())

    character_memory[character_id] = {
        "id": character_id,
        "details": character,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    return {
        "status": "saved",
        "character": character_memory[character_id]
    }


@app.get("/api/characters")
def list_characters():
    return list(character_memory.values())


@app.get("/api/characters/{character_id}")
def get_character(character_id: str):
    if character_id not in character_memory:
        raise HTTPException(
            status_code=404,
            detail="Character not found"
        )

    return character_memory[character_id]
    
