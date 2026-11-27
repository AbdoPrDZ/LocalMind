"""HTTP API interface tests against the FastAPI app via TestClient."""

import json
import threading
import time

import pytest
from fastapi.testclient import TestClient

import apps.api.store as api_store_mod
from apps.api.main import app


@pytest.fixture()
def api_store():
  api_store_mod.CHAT_STORE._chats.clear()
  api_store_mod.CHAT_STORE._locks.clear()
  api_store_mod.QUESTIONS._items.clear()
  yield
  api_store_mod.CHAT_STORE.close_all()
  api_store_mod.CHAT_STORE._chats.clear()
  api_store_mod.CHAT_STORE._locks.clear()
  api_store_mod.QUESTIONS._items.clear()


def _fake_llm(payloads):
  class _FakeLLM:
    stream_marker = None

    def __init__(self, payloads):
      self.payloads = list(payloads)
      self.calls = 0

    def create_chat_completion(self, messages, tools=None, max_tokens=1024, stream=False):
      payload = self.payloads[self.calls]
      self.calls += 1
      return payload(messages, stream)

  return _FakeLLM(payloads)


def _plain(text):
  def _round(messages, stream):
    return {"choices": [{"message": {"role": "assistant", "content": text}}], "usage": {}}
  return _round


def _text_stream(*parts):
  def _round(messages, stream):
    assert stream is True
    for part in parts:
      yield {"choices": [{"delta": {"content": part}}]}
  return _round


def _ask_user_round(question, options):
  args = json.dumps({"question": question, "options": options, "allow_free_text": False})
  def _round(messages, stream):
    return {"choices": [{"message": {
      "role": "assistant",
      "content": "",
      "tool_calls": [{
        "id": "q1",
        "type": "function",
        "function": {"name": "ask_user", "arguments": args},
      }],
    }}], "usage": {}}
  return _round


def test_health_and_settings(db, api_store):
  with TestClient(app) as client:
    assert client.get("/api/health").json() == {"status": "ok"}
    info = client.get("/api/").json()
    assert info["service"] == "LocalMind API"

    settings = client.get("/api/settings").json()
    assert settings["provider"] == "gemini"
    assert settings["model"]
    assert settings["stored_provider"] is None


def test_create_chat_and_read_endpoints(db, api_store):
  with TestClient(app) as client:
    created = client.post("/api/chats", json={"title": "api test"})
    assert created.status_code == 201
    chat = created.json()
    assert chat["title"] == "api test"
    assert chat["history"] == []
    assert chat["tools"]

    chat_id = chat["id"]
    assert client.get(f"/api/chats/{chat_id}/context").json()["context"] is None
    assert client.get(f"/api/chats/{chat_id}/history").json() == []
    tools = client.get(f"/api/chats/{chat_id}/tools").json()["tools"]
    assert "ask_user" in tools and "list_projects" in tools
    usage = client.get(f"/api/chats/{chat_id}/usage").json()
    assert usage["session"]["chat_id"] == chat_id
    assert usage["chat_totals"]["sessions"] == 1

    assert client.get("/api/chats").json()[0]["id"] == chat_id


def test_unknown_chat_returns_404(db, api_store):
  with TestClient(app) as client:
    assert client.get("/api/chats/999999").status_code == 404
    assert client.post("/api/chats/999999/messages", json={"message": "hi"}).status_code == 404
    assert client.get("/api/chats/999999/history").status_code == 404


def test_send_message_persists_and_returns_answer(db, api_store, monkeypatch):
  monkeypatch.setattr("utils.agent.get_llm", lambda: _fake_llm([_plain("There are 3 projects.")]))

  with TestClient(app) as client:
    chat_id = client.post("/api/chats", json={}).json()["id"]
    result = client.post(f"/api/chats/{chat_id}/messages", json={"message": "list projects?"})

    assert result.status_code == 200
    body = result.json()
    assert body["answer"] == "There are 3 projects."
    assert body["message"] == "list projects?"
    assert body["chat_id"] == chat_id

    history = client.get(f"/api/chats/{chat_id}/history").json()
    assert [m["role"] for m in history] == ["user", "assistant"]
    assert history[0]["content"] == "list projects?"


def test_stream_message_returns_sse_chunks(db, api_store, monkeypatch):
  monkeypatch.setattr("utils.agent.get_llm", lambda: _fake_llm([_text_stream("hel", "lo")]))

  with TestClient(app) as client:
    chat_id = client.post("/api/chats", json={}).json()["id"]
    response = client.post(
      f"/api/chats/{chat_id}/messages/stream",
      json={"message": "hi"},
      headers={"Accept": "text/event-stream"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    chunks = []
    for line in response.text.splitlines():
      if line.startswith("data: "):
        payload = json.loads(line[len("data: "):])
        if "chunk" in payload:
          chunks.append(payload["chunk"])
    assert "".join(chunks) == "hello"

    history = client.get(f"/api/chats/{chat_id}/history").json()
    assert [m["role"] for m in history] == ["user", "assistant"]


def test_answer_question_endpoint(db, api_store):
  with TestClient(app) as client:
    chat_id = client.post("/api/chats", json={}).json()["id"]
    item = api_store_mod.QUESTIONS.create(chat_id, "Pick one", ["a", "b"], False)

    assert client.get(f"/api/chats/{chat_id}/questions").json()[0]["id"] == item.id
    response = client.post(
      f"/api/chats/{chat_id}/questions/{item.id}/answer",
      json={"answer": "b"},
    )
    assert response.status_code == 200
    assert response.json()["state"] == "answered"

    # A second answer is rejected once the question is answered.
    again = client.post(
      f"/api/chats/{chat_id}/questions/{item.id}/answer",
      json={"answer": "a"},
    )
    assert again.status_code == 409

    # Unknown question id → 404.
    missing = client.post(
      f"/api/chats/{chat_id}/questions/nope/answer",
      json={"answer": "a"},
    )
    assert missing.status_code == 404


def test_question_handler_blocks_until_answered(monkeypatch):
  monkeypatch.setattr(api_store_mod, "QUESTION_TIMEOUT", 5.0)

  holder: dict = {}
  handler = api_store_mod.make_question_handler(holder)
  holder["chat_id"] = 3

  results: list = []
  thread = threading.Thread(target=lambda: results.append(handler("What color?", ["red", "blue"], False)))
  thread.start()

  deadline = time.time() + 3
  while not api_store_mod.QUESTIONS.list_for_chat(3) and time.time() < deadline:
    time.sleep(0.005)
  question = api_store_mod.QUESTIONS.list_for_chat(3)[0]
  assert question["question"] == "What color?"

  assert api_store_mod.QUESTIONS.respond(question["id"], "blue")
  thread.join(timeout=3)
  assert results == ["blue"]
  assert api_store_mod.QUESTIONS.get(question["id"]).state == "answered"


def test_question_handler_times_out_to_dismissed(monkeypatch):
  monkeypatch.setattr(api_store_mod, "QUESTION_TIMEOUT", 0.2)

  handler = api_store_mod.make_question_handler({"chat_id": 4})
  assert handler("Really?", None, False) is None
  # Dismissed questions no longer show as pending.
  assert api_store_mod.QUESTIONS.list_for_chat(4) == []


def test_ask_user_round_trip_through_api(db, api_store, monkeypatch):
  monkeypatch.setattr(api_store_mod, "QUESTION_TIMEOUT", 10.0)
  monkeypatch.setattr(
    "utils.agent.get_llm",
    lambda: _fake_llm([
      _ask_user_round("Which color?", ["red", "blue"]),
      _plain("You chose blue."),
    ]),
  )

  with TestClient(app) as client:
    chat_id = client.post("/api/chats", json={}).json()["id"]

    in_flight: dict = {}

    def send_in_thread():
      in_flight["response"] = client.post(
        f"/api/chats/{chat_id}/messages",
        json={"message": "ask me a question"},
      )

    thread = threading.Thread(target=send_in_thread)
    thread.start()

    deadline = time.time() + 5
    while not api_store_mod.QUESTIONS.list_for_chat(chat_id) and time.time() < deadline:
      time.sleep(0.01)
    question = api_store_mod.QUESTIONS.list_for_chat(chat_id)[0]
    assert question["question"] == "Which color?"

    answered = client.post(
      f"/api/chats/{chat_id}/questions/{question['id']}/answer",
      json={"answer": "blue"},
    )
    assert answered.status_code == 200

    thread.join(timeout=10)
    assert in_flight["response"].status_code == 200
    assert in_flight["response"].json()["answer"] == "You chose blue."


def test_select_model_endpoint(db, api_store):
  with TestClient(app) as client:
    bad = client.post("/api/settings/model", json={"provider": "bogus", "model": "x"})
    assert bad.status_code == 400
    assert "Unknown provider" in bad.json()["detail"]

    # free provider + a real keyless model needs no API key.
    switched = client.post("/api/settings/model", json={"provider": "free", "model": "openai-fast"})
    assert switched.status_code == 200
    assert switched.json()["provider"] == "free"
    assert switched.json()["model"] == "openai-fast"
    assert switched.json()["stored_provider"] == "free"


def test_close_chat_endpoint(db, api_store):
  with TestClient(app) as client:
    chat_id = client.post("/api/chats", json={}).json()["id"]
    closed = client.post(f"/api/chats/{chat_id}/close")
    assert closed.status_code == 200
    assert closed.json()["closed"] is True
    # Closing an uncached but existing chat is still idempotent.
    assert client.post(f"/api/chats/999999/close").status_code == 404