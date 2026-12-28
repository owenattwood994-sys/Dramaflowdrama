from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="DRAMAFLOW AI Engine",
    description="Private AI drama production engine",
    version="0.1.0"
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


jobs = {}


@app.get("/")
def home():
    return {
        "name": "DRAMAFLOW AI Engine",
        "status": "online",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/status")
def engine_status():
    return {
        "engine": "DRAMAFLOW AI",
        "status": "ready",
        "connected_models": [],
        "message": "Waiting for local AI models to be connected."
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
        "message": "Job received. AI generation models are not connected yet."
    }

    jobs[job_id] = job
    return job


@app.get("/api/jobs")
def list_jobs():
    return list(jobs.values())


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    return jobs[job_id]
