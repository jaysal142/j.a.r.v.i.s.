"""
Entrypoint. Run with: uv run uvicorn jarvis_server.main:app --reload

Deliberately minimal right now (health check only) — this is Phase 0
scaffolding, proving the app boots and config loads correctly. Chat
routes get wired in during Phase 1.
"""

from fastapi import FastAPI

from jarvis_server.config import get_settings

app = FastAPI(title="JARVIS")
settings = get_settings()


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "llm_backend": settings.llm.backend,
        "voice_enabled": settings.features.voice_enabled,
    }
