import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.providers.ace_step import AceStepProvider, AceStepProviderError

app = FastAPI(
    title="SONIX AI Backend",
    version="0.3.0",
    description="Backend API for the SONIX AI music generation platform.",
)


class GenerationRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    lyrics: str | None = Field(default=None, max_length=10000)
    instrumental: bool = False


def get_provider() -> AceStepProvider:
    base_url = os.getenv("ACESTEP_API_URL")
    if not base_url:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "MUSIC_PROVIDER_NOT_CONFIGURED",
                "message": "Set ACESTEP_API_URL to connect an ACE-Step server.",
            },
        )
    return AceStepProvider(base_url, os.getenv("ACESTEP_API_KEY"))


@app.get("/health")
def health_check():
    """Report backend health and whether an ACE-Step URL is configured."""
    configured = bool(os.getenv("ACESTEP_API_URL"))
    return {
        "status": "ok",
        "service": "sonix-backend",
        "music_generation": "configured" if configured else "not_configured",
    }


@app.post("/api/v1/generations", status_code=202)
def create_generation(request: GenerationRequest):
    """Submit a generation task to the configured ACE-Step 1.5 server."""
    payload = {
        "prompt": request.prompt,
        "lyrics": "" if request.instrumental else (request.lyrics or ""),
        "task_type": "text2music",
        "thinking": False,
        "audio_format": "mp3",
    }

    try:
        result = get_provider().submit_generation(payload)
    except AceStepProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail={"code": "MUSIC_PROVIDER_ERROR", "message": str(exc)},
        ) from exc

    return {
        "status": "queued",
        "provider": "ace-step-1.5",
        "task_id": result["task_id"],
        "queue_position": result.get("queue_position"),
    }


@app.get("/api/v1/generations/{task_id}")
def get_generation(task_id: str):
    """Return the current state and audio result for a generation task."""
    try:
        item = get_provider().query_generation(task_id)
    except AceStepProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail={"code": "MUSIC_PROVIDER_ERROR", "message": str(exc)},
        ) from exc

    status_code = item.get("status")
    status_map = {0: "processing", 1: "succeeded", 2: "failed"}
    if status_code not in status_map:
        raise HTTPException(
            status_code=502,
            detail={"code": "INVALID_PROVIDER_STATUS", "message": "ACE-Step returned an unknown task status."},
        )

    return {
        "task_id": task_id,
        "status": status_map[status_code],
        "result": item.get("result") if status_code == 1 else None,
    }
