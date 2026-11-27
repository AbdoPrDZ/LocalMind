from fastapi import APIRouter

from apps.api.controller import routers

PREFIX = "/api"
router = APIRouter(tags=["api"])

for r in routers:
  router.include_router(r)