from pathlib import Path

from fastapi import FastAPI, APIRouter
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

PREFIX = "/web"
router = APIRouter(tags=["web"])


def mount_web_routes(app: FastAPI) -> None:
  """Mount web static-file serving onto the app."""
  if (STATIC_DIR / "index.html").is_file():
    _assets = STATIC_DIR / "assets"
    if _assets.is_dir():
      app.mount("/assets", StaticFiles(directory=_assets), name="web-assets")

    @app.get("/", include_in_schema=False)
    def serve_root() -> FileResponse:
      return FileResponse(STATIC_DIR / "index.html")

    @app.get("/api")
    def serve_api_redirect() -> dict:
      return {"service": "LocalMind API", "docs": "/docs", "openapi": "/openapi.json"}

    @app.get("/{path:path}", include_in_schema=False)
    def serve_spa(path: str) -> FileResponse:
      if path.startswith(("docs", "openapi.json", "redoc", "assets")):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found.")
      candidate = STATIC_DIR / path
      if path and candidate.is_file():
        return FileResponse(candidate)
      return FileResponse(STATIC_DIR / "index.html")