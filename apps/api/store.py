"""Shared state and helpers for the HTTP API controllers.

Owns the live ``Chat`` cache (one ``Chat`` object per chat id, each with its
own usage session and per-chat send lock) and the pending-question registry
that lets API clients answer ``ask_user`` / ``run_command`` questions over
HTTP. Also provides the small database/response helpers the controllers use so
plain reads never build a ``Chat`` or touch the LLM.
"""

import os
import sys
import threading
import time
import uuid
from typing import Optional

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from utils.env import ENV  # noqa: E402

ENV.init()

from fastapi import HTTPException  # noqa: E402
from sqlalchemy import select  # noqa: E402

from apps.base import Chat  # noqa: E402
from database import get_session  # noqa: E402
from models.chat import Chat as ChatRecord  # noqa: E402
from models.message import Message as MessageRecord  # noqa: E402
from services.usage import UsageService  # noqa: E402
from tools.ask import QuestionHandler  # noqa: E402

#: How long the ``ask_user``/``run_command`` tools wait for an answer posted to
#: the API before reporting the question as dismissed (seconds).
QUESTION_TIMEOUT = float((ENV.get("API_QUESTION_TIMEOUT", default="120") or "120").strip())


class PendingQuestion:
  """One question the model asked while a send is blocked on it."""

  def __init__(
    self,
    chat_id: int,
    question: str,
    options: Optional[list[str]],
    allow_free_text: bool,
  ) -> None:
    self.id = uuid.uuid4().hex
    self.chat_id = chat_id
    self.question = question
    self.options = options
    self.allow_free_text = allow_free_text
    self.created_at = time.time()
    self.answer: Optional[str] = None
    self.state = "pending"
    self._event = threading.Event()

  def to_dict(self) -> dict:
    return {
      "id": self.id,
      "chat_id": self.chat_id,
      "question": self.question,
      "options": self.options,
      "allow_free_text": self.allow_free_text,
      "state": self.state,
      "created_at": self.created_at,
    }


class QuestionStore:
  """Registry of pending questions so their answers can be posted via HTTP."""

  def __init__(self) -> None:
    self._items: dict[str, PendingQuestion] = {}
    self._lock = threading.Lock()

  def create(
    self,
    chat_id: int,
    question: str,
    options: Optional[list[str]],
    allow_free_text: bool,
  ) -> PendingQuestion:
    item = PendingQuestion(chat_id, question, options, allow_free_text)
    with self._lock:
      self._items[item.id] = item
    return item

  def get(self, question_id: str) -> Optional[PendingQuestion]:
    with self._lock:
      return self._items.get(question_id)

  def list_for_chat(self, chat_id: int) -> list[dict]:
    with self._lock:
      return [
        item.to_dict()
        for item in self._items.values()
        if item.chat_id == chat_id and item.state == "pending"
      ]

  def respond(self, question_id: str, answer: str) -> bool:
    item = self.get(question_id)
    if item is None or item.state != "pending":
      return False
    item.answer = answer
    item.state = "answered"
    item._event.set()
    return True


QUESTIONS = QuestionStore()


def make_question_handler(chat_holder: dict) -> QuestionHandler:
  """A question handler that blocks until the client answers via the API.

  ``chat_holder`` is a one-element mutable box the caller fills with the chat
  id once it exists; without it the tool is told the user cannot be asked.
  """
  def handler(
    question: str,
    options: Optional[list[str]],
    allow_free_text: bool,
  ) -> Optional[str]:
    chat_id = chat_holder.get("chat_id")
    if chat_id is None:
      return None
    item = QUESTIONS.create(chat_id, question, options, allow_free_text)
    if item._event.wait(QUESTION_TIMEOUT):
      return item.answer
    item.state = "dismissed"
    return None

  return handler


class ChatStore:
  """Live ``Chat`` instances per chat id, with a per-chat send lock."""

  def __init__(self) -> None:
    self._chats: dict[int, Chat] = {}
    self._locks: dict[int, threading.Lock] = {}
    self._lock = threading.Lock()

  def lock(self, chat_id: int) -> threading.Lock:
    with self._lock:
      return self._locks.setdefault(chat_id, threading.Lock())

  def cached(self, chat_id: int) -> Optional[Chat]:
    with self._lock:
      return self._chats.get(chat_id)

  def get(self, chat_id: int) -> Chat:
    """Return the cached chat or resume it from the database (raises ``ValueError`` if unknown)."""
    cached = self.cached(chat_id)
    if cached is not None:
      return cached
    with self.lock(chat_id):
      cached = self._chats.get(chat_id)
      if cached is None:
        holder = {"chat_id": chat_id}
        chat = Chat.load(chat_id, question_handler=make_question_handler(holder))
        self._chats[chat_id] = chat
        cached = chat
    return cached

  def create(
    self,
    title: Optional[str] = None,
    system_prompt: Optional[str] = None,
    max_tokens: int = 1024,
  ) -> Chat:
    holder: dict = {}
    chat = Chat.create(
      title=title,
      system_prompt=system_prompt,
      max_tokens=max_tokens,
      question_handler=make_question_handler(holder),
    )
    holder["chat_id"] = chat.id
    with self._lock:
      self._chats[chat.id] = chat
    return chat

  def close(self, chat_id: int) -> bool:
    with self._lock:
      chat = self._chats.pop(chat_id, None)
      lock = self._locks.pop(chat_id, None)
    if lock is not None:
      lock.acquire()
      lock.release()
    if chat is not None:
      chat.close()
      return True
    if self._record_exists(chat_id):
      return True
    return False

  def close_all(self) -> None:
    with self._lock:
      chats = list(self._chats.values())
      self._chats.clear()
      self._locks.clear()
    for chat in chats:
      chat.close()

  def reopen_all_usage(self, provider: str, model: str) -> None:
    """Open a fresh usage session on every live chat (provider/model switch)."""
    with self._lock:
      chats = list(self._chats.values())
    for chat in chats:
      chat.reopen_usage(provider, model)

  @staticmethod
  def _record_exists(chat_id: int) -> bool:
    session = get_session()
    try:
      return session.get(ChatRecord, chat_id) is not None
    finally:
      session.close()


CHAT_STORE = ChatStore()


def get_chat_record_or_404(chat_id: int) -> ChatRecord:
  """Load a chat row or raise a 404."""
  session = get_session()
  try:
    row = session.get(ChatRecord, chat_id)
    if row is None:
      raise HTTPException(status_code=404, detail=f"Chat {chat_id} not found.")
    session.expunge(row)
    return row
  finally:
    session.close()


def ensure_chat(chat_id: int) -> Chat:
  """Return the cached/resumed chat for a send, or raise a 404."""
  try:
    return CHAT_STORE.get(chat_id)
  except ValueError as exc:
    raise HTTPException(status_code=404, detail=str(exc))


def history_rows(chat_id: int) -> list[dict]:
  session = get_session()
  try:
    rows = session.scalars(
      select(MessageRecord)
      .where(MessageRecord.chat_id == chat_id)
      .order_by(MessageRecord.id)
    ).all()
    return [{"role": row.role, "content": row.content} for row in rows]
  finally:
    session.close()


def usage_response(chat_id: int) -> dict:
  cached = CHAT_STORE.cached(chat_id)
  open_session = None
  if cached is not None and cached.usage_session_id is not None:
    open_session = UsageService.get_session(cached.usage_session_id) or None
  return {
    "session": open_session,
    "chat_totals": UsageService.totals_for_chat(chat_id),
    "global_totals": UsageService.totals(),
    "by_model": UsageService.totals_by_model(),
  }


def chat_detail(chat_id: int) -> dict:
  record = get_chat_record_or_404(chat_id)
  cached = CHAT_STORE.cached(chat_id)
  tools = [t.name for t in cached.tools] if cached is not None else []
  return {
    "id": record.id,
    "title": record.title,
    "context": record.context,
    "history": history_rows(chat_id),
    "tools": tools,
    "usage": usage_response(chat_id),
  }