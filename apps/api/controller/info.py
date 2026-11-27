"""Service info, health and global-context endpoints."""

from typing import Optional

from fastapi import APIRouter

from apps.api.store import get_chat_record_or_404
from services.global_context import build_global_context

router = APIRouter(tags=["info"])


@router.get("/")
def info() -> dict:
  return {"service": "LocalMind API", "docs": "/docs", "openapi": "/openapi.json"}


@router.get("/health")
def health() -> dict:
  return {"status": "ok"}


@router.get("/global-context")
def get_global_context(chat_id: Optional[int] = None) -> dict:
  if chat_id is not None:
    get_chat_record_or_404(chat_id)
  return {"context": build_global_context(current_chat_id=chat_id) or None}