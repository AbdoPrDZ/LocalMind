from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from utils.registry import register_model
from utils.time import utcnow

from utils.model import BaseModel


@register_model(create=False, update=False, delete=False)
class Page(BaseModel):
  __tablename__ = "pages"
  __description__ = "An AI-generated web page with HTML/CSS/JS content."

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
  content: Mapped[str] = mapped_column(Text, nullable=False)
  created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
  updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
