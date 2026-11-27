from fastapi import APIRouter, HTTPException

from apps.api.schemas import PageCreateRequest
from services.pages import get_page, list_pages, create_page, update_page, delete_page

PREFIX = "/pages"
router = APIRouter(tags=["pages"])


@router.get("")
def list_pages_route() -> dict:
  return {"pages": list_pages()}


@router.get("/{name}")
def get_page_route(name: str) -> dict:
  page = get_page(name)
  if page is None:
    raise HTTPException(status_code=404, detail=f"Page '{name}' not found.")
  return page


@router.post("")
def create_page_route(req: PageCreateRequest) -> dict:
  result = create_page(req.name, req.content)
  if result is None:
    raise HTTPException(status_code=409, detail=f"Page '{req.name}' already exists.")
  return result


@router.put("/{name}")
def update_page_route(name: str, req: PageCreateRequest) -> dict:
  ok = update_page(name, req.content)
  if not ok:
    raise HTTPException(status_code=404, detail=f"Page '{name}' not found.")
  return {"name": name, "content": req.content}


@router.delete("/{name}")
def delete_page_route(name: str) -> dict:
  ok = delete_page(name)
  if not ok:
    raise HTTPException(status_code=404, detail=f"Page '{name}' not found.")
  return {"deleted": name}