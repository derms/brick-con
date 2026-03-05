"""Unified Insights App - FastAPI backend serving insight data and static frontend."""

import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Unified Insights")

INSIGHTS_PATH = Path(__file__).parent / "frontend" / "dist" / "insights.json"
FRONTEND_DIR = Path(__file__).parent / "frontend" / "dist"


@app.get("/api/insights")
async def get_insights():
    """Return all 10 insights with their data."""
    if INSIGHTS_PATH.exists():
        with open(INSIGHTS_PATH) as f:
            return json.load(f)
    return {"insights": [], "hero_metrics": []}


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


# Serve React frontend
if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve React SPA - all non-API routes return index.html."""
        file_path = FRONTEND_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(FRONTEND_DIR / "index.html")
