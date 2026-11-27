import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from sqlalchemy import select
from database import get_session
from models.page import Page as PageRecord


def get_page(name: str) -> dict | None:
  session = get_session()
  try:
    row = session.get(PageRecord, name)
    if row is None:
      return None
    return {"name": row.name, "content": row.content, "created_at": str(row.created_at), "updated_at": str(row.updated_at)}
  finally:
    session.close()


def list_pages() -> list[dict]:
  session = get_session()
  try:
    return [
      {"name": row.name, "created_at": str(row.created_at), "updated_at": str(row.updated_at)}
      for row in session.scalars(select(PageRecord).order_by(PageRecord.name))
    ]
  finally:
    session.close()


def create_page(name: str, content: str) -> dict:
  session = get_session()
  try:
    existing = session.get(PageRecord, name)
    if existing is not None:
      return None
    page = PageRecord(name=name, content=content)
    session.add(page)
    session.commit()
    return {"name": page.name, "content": page.content}
  finally:
    session.close()


def update_page(name: str, content: str) -> bool:
  session = get_session()
  try:
    row = session.get(PageRecord, name)
    if row is None:
      return False
    row.content = content
    session.commit()
    return True
  finally:
    session.close()


def delete_page(name: str) -> bool:
  session = get_session()
  try:
    row = session.get(PageRecord, name)
    if row is None:
      return False
    session.delete(row)
    session.commit()
    return True
  finally:
    session.close()