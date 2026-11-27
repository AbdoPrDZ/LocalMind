"""Request/response models for the HTTP API interface."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ChatCreateRequest(BaseModel):
  title: Optional[str] = None
  system_prompt: Optional[str] = None
  max_tokens: int = Field(default=1024, ge=1, le=65_536)


class MessageRequest(BaseModel):
  message: str = Field(min_length=1, max_length=100_000)


class ModelSelectionRequest(BaseModel):
  provider: str = Field(min_length=1)
  model: str = Field(min_length=1)


class QuestionAnswerRequest(BaseModel):
  answer: str = Field(min_length=1, max_length=10_000)


class MessageItem(BaseModel):
  role: str
  content: str


class ChatListItem(BaseModel):
  id: int
  title: Optional[str] = None
  created_at: datetime
  context: Optional[str] = None
  messages: int


class ChatDetail(BaseModel):
  id: int
  title: Optional[str] = None
  context: Optional[str] = None
  history: list[MessageItem] = []
  tools: list[str] = []
  usage: dict[str, Any] = {}


class SendResponse(BaseModel):
  chat_id: int
  title: Optional[str] = None
  message: str
  answer: str


class SettingsResponse(BaseModel):
  provider: str
  model: str
  stored_provider: Optional[str] = None
  stored_model: Optional[str] = None


class QuestionItem(BaseModel):
  id: str
  chat_id: int
  question: str
  options: Optional[list[str]] = None
  allow_free_text: bool
  state: str
  created_at: float


class PageCreateRequest(BaseModel):
  name: str
  content: str


class PageItem(BaseModel):
  name: str
  content: str
  created_at: str
  updated_at: str


class PageListResponse(BaseModel):
  pages: list[PageItem]