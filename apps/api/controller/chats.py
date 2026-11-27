"""Chat CRUD, history, context, usage and lifecycle endpoints."""

from fastapi import APIRouter, HTTPException

from apps.api.schemas import ChatCreateRequest, ChatDetail, ChatListItem, MessageItem
from apps.api.store import (
  CHAT_STORE,
  chat_detail,
  get_chat_record_or_404,
  history_rows,
  usage_response,
)
from apps.base import Chat

router = APIRouter(tags=["chats"])


@router.get("/chats", response_model=list[ChatListItem])
def list_chats(limit: int = 50) -> list[dict]:
  return Chat.list_chats(limit=min(max(limit, 1), 500))


@router.post("/chats", response_model=ChatDetail, status_code=201)
def create_chat(req: ChatCreateRequest) -> dict:
  chat = CHAT_STORE.create(title=req.title, system_prompt=req.system_prompt, max_tokens=req.max_tokens)
  return chat_detail(chat.id)


@router.get("/chats/{chat_id}", response_model=ChatDetail)
def get_chat(chat_id: int) -> dict:
  return chat_detail(chat_id)


@router.get("/chats/{chat_id}/history", response_model=list[MessageItem])
def get_history(chat_id: int) -> list[dict]:
  get_chat_record_or_404(chat_id)
  return history_rows(chat_id)


@router.get("/chats/{chat_id}/context")
def get_context(chat_id: int) -> dict:
  record = get_chat_record_or_404(chat_id)
  return {"chat_id": chat_id, "context": record.context}


@router.get("/chats/{chat_id}/usage")
def get_usage(chat_id: int) -> dict:
  get_chat_record_or_404(chat_id)
  return usage_response(chat_id)


@router.post("/chats/{chat_id}/usage/close")
def close_usage(chat_id: int) -> dict:
  get_chat_record_or_404(chat_id)
  cached = CHAT_STORE.cached(chat_id)
  if cached is None:
    return {"chat_id": chat_id, "session_closed": False}
  cached.close()
  return {"chat_id": chat_id, "session_closed": True}


@router.get("/chats/{chat_id}/tools")
def get_tools(chat_id: int) -> dict:
  get_chat_record_or_404(chat_id)
  cached = CHAT_STORE.cached(chat_id)
  if cached is None:
    return {"chat_id": chat_id, "tools": []}
  return {"chat_id": chat_id, "tools": [t.name for t in cached.tools]}


@router.post("/chats/{chat_id}/close")
def close_chat(chat_id: int) -> dict:
  closed = CHAT_STORE.close(chat_id)
  if not closed:
    raise HTTPException(status_code=404, detail=f"Chat {chat_id} not found.")
  return {"chat_id": chat_id, "closed": True}