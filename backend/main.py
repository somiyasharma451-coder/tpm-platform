from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from backend.routes import analyze, ask, briefing, dashboard

# Load .env from project root (parent of backend/), regardless of cwd when uvicorn starts.
_project_root = Path(__file__).resolve().parent.parent
# override=True ensures values from .env replace empty/incorrect shell exports (common during local dev).
load_dotenv(_project_root / ".env", override=True)


def create_app() -> FastAPI:
    app = FastAPI(title="TPM Intelligence Platform", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
    app.include_router(briefing.router, prefix="/api/briefing", tags=["briefing"])
    app.include_router(ask.router, prefix="/api/ask", tags=["ask"])
    app.include_router(analyze.router, prefix="/api/analyze", tags=["analyze"])

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
