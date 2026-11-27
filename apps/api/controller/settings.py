"""LLM provider/model settings endpoints."""

from fastapi import APIRouter, HTTPException

from apps.api.schemas import ModelSelectionRequest, SettingsResponse
from apps.api.store import CHAT_STORE
from services.settings import SettingsService, resolve_model, resolve_provider

router = APIRouter(tags=["settings"])


def _current() -> dict:
  provider = resolve_provider()
  return {
    "provider": provider,
    "model": resolve_model(provider),
    "stored_provider": SettingsService.get_provider(),
    "stored_model": SettingsService.get_model(provider),
  }


@router.get("/settings", response_model=SettingsResponse)
def get_settings() -> dict:
  return _current()


@router.post("/settings/model", response_model=SettingsResponse)
def select_model(req: ModelSelectionRequest) -> dict:
  error = SettingsService.select_model(req.provider, req.model)
  if error:
    raise HTTPException(status_code=400, detail=error)

  CHAT_STORE.reopen_all_usage(resolve_provider(), resolve_model(resolve_provider()))

  return _current()