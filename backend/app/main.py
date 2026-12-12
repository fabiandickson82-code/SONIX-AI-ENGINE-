import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.providers.ace_step import AceStepProvider, AceStepProviderError

app = FastAPI(
    title="SONIX AI Backend",
    version="0.2.0",
    description="Backend API for the SONIX AI music generation platform.",
)


class GenerationRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    lyrics: str | None = Field(default=None, max_length=10000)
    instrumental: bool = False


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
    base_url = os.getenv("ACESTEP_API_URL")
    if not base_url:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "MUSIC_PROVIDER_NOT_CONFIGURED",
                "message": "Set ACESTEP_API_URL to connect an ACE-Step server.",
            },
        )

    payload = {
        "prompt": request.prompt,
        "lyrics": "" if request.instrumental else (request.lyrics or ""),
        "task_type": "text2music",
        "thinking": False,
        "audio_format": "mp3",
    }

    api_key = os.getenv("ACESTEP_API_KEY")
    try:
        result = AceStepProvider(base_url, api_key).submit_generation(payload)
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
