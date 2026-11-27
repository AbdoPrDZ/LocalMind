"""HTTP API controllers: thin FastAPI routers over the shared store and service."""

from fastapi import APIRouter

from apps.api.controller import chats, info, messages, questions, settings

routers: list[APIRouter] = [
  info.router,
  settings.router,
  chats.router,
  messages.router,
  questions.router,
]

__all__ = ["routers"]