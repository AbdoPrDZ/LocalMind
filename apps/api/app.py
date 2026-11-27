"""FastAPI app factory — creates the base application instance.

Usage::

  from apps.api.app import create_app

  app = create_app()  # includes API + pages routes, no web serving
  app = create_app(include_web=True)  # also serves the web UI
"""

from apps.api.routes import register_routes, mount_web_routes
from apps.api.store import CHAT_STORE
from database import init_db


def create_app(include_web: bool = False) -> "FastAPI":
  """Create the base ``FastAPI`` application with API routes, pages
  routes, and optionally web static-file routes."""

  from contextlib import asynccontextmanager
  from fastapi import FastAPI

  @asynccontextmanager
  async def _lifespan(app: FastAPI):
    init_db()
    yield
    CHAT_STORE.close_all()

  app = FastAPI(
    title="LocalMind API",
    description="HTTP API for LocalMind: LLM chats served by the shared Chat service.",
    version="0.1.0",
    lifespan=_lifespan,
  )

  register_routes(app)

  if include_web:
    mount_web_routes(app)

  return app
