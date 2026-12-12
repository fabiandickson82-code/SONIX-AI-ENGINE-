from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="SONIX AI Backend",
    version="0.1.0",
    description="Backend API for the SONIX AI music generation platform.",
)


class GenerationRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    lyrics: str | None = Field(default=None, max_length=10000)
    instrumental: bool = False


@app.get("/health")
def health_check():
    """Report backend health without claiming that music generation is ready."""
    return {
        "status": "ok",
        "service": "sonix-backend",
        "music_generation": "not_configured",
    }


@app.post("/api/v1/generations", status_code=202)
def create_generation(request: GenerationRequest):
    """Temporary, honest placeholder until ACE-Step is connected."""
    raise HTTPException(
        status_code=503,
        detail={
            "code": "MUSIC_PROVIDER_NOT_CONFIGURED",
            "message": (
                "The SONIX backend is running, but ACE-Step 1.5 "
                "has not been connected yet."
            ),
        },
    )
