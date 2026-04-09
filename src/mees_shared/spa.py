"""SPA serving and health endpoint helpers."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def mount_spa(app: FastAPI, static_dir: Path) -> None:
    """Mount React SPA serving on a FastAPI app.

    Adds:
    - /health endpoint
    - /assets static file serving
    - Catch-all route that serves index.html for SPA client-side routing
    """

    @app.get("/health")
    def health():
        return {"status": "ok"}

    if static_dir.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=static_dir / "assets"),
            name="static-assets",
        )

        @app.get("/{full_path:path}")
        async def serve_spa(request: Request, full_path: str):
            file_path = static_dir / full_path
            if full_path and file_path.is_file():
                return FileResponse(file_path)
            return FileResponse(static_dir / "index.html")
