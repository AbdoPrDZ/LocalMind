"""Message send endpoints: non-streaming and SSE streaming."""

import json
from collections.abc import Generator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from apps.api.schemas import MessageRequest, SendResponse
from apps.api.store import CHAT_STORE, ensure_chat

router = APIRouter(tags=["messages"])


@router.post("/chats/{chat_id}/messages", response_model=SendResponse)
def send_message(chat_id: int, req: MessageRequest) -> dict:
  chat = ensure_chat(chat_id)
  with CHAT_STORE.lock(chat_id):
    try:
      answer = chat.send(req.message)
    except Exception as exc:  # noqa: BLE001 - surface the provider error to the client
      raise HTTPException(status_code=502, detail=f"LLM call failed: {exc}")
  return {"chat_id": chat_id, "title": chat.title, "message": req.message, "answer": answer}


@router.post("/chats/{chat_id}/messages/stream")
def stream_message(chat_id: int, req: MessageRequest) -> StreamingResponse:
  chat = ensure_chat(chat_id)

  def event_stream() -> Generator[str, None, None]:
    with CHAT_STORE.lock(chat_id):
      try:
        for chunk in chat.send_stream(req.message):
          yield f"data: {json.dumps({'chunk': chunk}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'done': True, 'title': chat.title}, ensure_ascii=False)}\n\n"
      except Exception as exc:  # noqa: BLE001 - send the error as an SSE event
        yield f"event: error\ndata: {json.dumps({'error': str(exc)}, ensure_ascii=False)}\n\n"

  return StreamingResponse(
    event_stream(),
    media_type="text/event-stream",
    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
  )