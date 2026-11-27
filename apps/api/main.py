"""HTTP API interface: a FastAPI server exposing the shared ``Chat`` service.

Mirrors the cmd app's features over HTTP: create/resume chats, send messages
(non-streaming and SSE streaming), inspect chats/context/usage, switch the LLM
provider/model and answer in-flight ``ask_user`` / ``run_command`` questions
through the API.

The routes are organized as plugins: the API, pages, and web static-file
routes are all mounted through ``apps.api.routes``.

Dev mode: run the Vite dev server in ``apps/web/`` (``npm run dev``) — it
proxies ``/api`` and ``/pages`` to this server. Production mode: ``npm run build``,
then ``python main.py api`` serves the API only, ``python main.py web`` serves
the API + web UI + pages.

    GET    /api/                            service info
    GET    /api/health                      liveness check
    GET    /api/settings                    active provider/model + overrides
    POST   /api/settings/model              switch provider/model (persisted)
    GET    /api/chats                       list chats
    POST   /api/chats                       create a chat
    GET    /api/chats/{id}                  chat detail (history, tools, usage)
    GET    /api/chats/{id}/history          message history
    GET    /api/chats/{id}/context          running context summary
    GET    /api/chats/{id}/usage            usage summary
    POST   /api/chats/{id}/usage/close      close the open usage session
    GET    /api/chats/{id}/tools            registered tools
    POST   /api/chats/{id}/messages         send a message (returns the answer)
    POST   /api/chats/{id}/messages/stream  send a message, SSE streaming
    GET    /api/chats/{id}/questions        questions waiting for an answer
    POST   /api/chats/{id}/questions/{qid}/answer   answer a pending question
    POST   /api/chats/{id}/close            close the chat + its usage session
    GET    /api/global-context              global-memory snapshot
    GET    /pages                           list pages
    GET    /pages/{name}                    get a page
    POST   /pages/{name}                    create a page
    PUT    /pages/{name}                    update a page
    DELETE /pages/{name}                    delete a page

A chat is only built (agent + tools + usage session) when it is created or a
message is sent; plain reads hit the database without touching the LLM.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from utils.env import ENV  # noqa: E402

ENV.init()

from apps.api.app import create_app  # noqa: E402


def main() -> None:
  parser = argparse.ArgumentParser(
    prog="LocalMind api",
    description="Local project management assistant (HTTP API).",
  )
  parser.add_argument("--host", default=ENV.get_api_host(), help="Bind address (default from API_HOST, else 127.0.0.1).")
  parser.add_argument("--port", type=int, default=ENV.get_api_port(), help="Bind port (default from API_PORT, else 8000).")
  parser.add_argument("--reload", action="store_true", help="Reload on file changes (development only).")
  parser.add_argument("--no-web", action="store_true", help="Run API + pages only without serving the web UI.")

  args = parser.parse_args()

  app = create_app(include_web=not args.no_web)

  import uvicorn

  uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
  main()