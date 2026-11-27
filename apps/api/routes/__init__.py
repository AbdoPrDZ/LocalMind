from . import api as api_plugin
from . import pages as pages_plugin

__all__ = ["register_routes", "mount_web_routes"]


def register_routes(app) -> None:
  """Register all route plugins onto the given FastAPI app."""
  for plugin in (api_plugin, pages_plugin):
    router = getattr(plugin, "router", None)
    prefix = getattr(plugin, "PREFIX", None)
    if router and prefix:
      app.include_router(router, prefix=prefix)


def mount_web_routes(app) -> None:
  """Mount web static-file serving onto the app."""
  from .web import mount_web_routes as _mount
  _mount(app)