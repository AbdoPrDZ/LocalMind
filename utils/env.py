import os
from pathlib import Path

import dotenv

# Always required, regardless of the LLM backend.
REQUIRED_ENV_VARS = [
  "DATABASE_URL",
]

# Only required when running the local llama-cpp backend.
LOCAL_REQUIRED_ENV_VARS = [
  "LLM_LOCAL_MODELS_DIR",
  "LLM_LOCAL_MODEL_NAME",
]

# .env sits next to modren-app/ (independent of the current working dir).
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

DEFAULT_OPENAI_MODEL = "openrouter/free"
DEFAULT_OPENAI_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_GEMINI_OPENAI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_API_HOST = "127.0.0.1"
DEFAULT_API_PORT = 8000


class ENV:

  @staticmethod
  def init():
    dotenv.load_dotenv(ENV_PATH, override=False)

    required = list(REQUIRED_ENV_VARS)

    provider = ENV.get_llm_provider()
    if provider == "local":
      required += LOCAL_REQUIRED_ENV_VARS

    for var in required:
      if os.getenv(var) is None:
        raise ValueError(f"Environment variable {var} is required but not set.")

  @staticmethod
  def get(key: str, default: str = None, required: bool = False) -> str:
    value = os.getenv(key, default)

    if required and value is None:
      raise ValueError(f"Environment variable {key} is required but not set.")

    return value

  @staticmethod
  def get_llm_provider() -> str:
    return (ENV.get("LLM_PROVIDER", default="local") or "local").strip().lower()

  @staticmethod
  def get_gemini_api_key() -> str:
    value = ENV.get("LLM_GEMINI_API_KEY")

    if not value:
      raise ValueError(
        "LLM_GEMINI_API_KEY is required when LLM_PROVIDER=gemini (or when using "
        "a gemini-* model through LLM_PROVIDER=openai). "
        "Get one at https://aistudio.google.com/apikey."
      )

    return value

  @staticmethod
  def get_openai_base_url() -> str:
    return ENV.get("LLM_OPENAI_BASE_URL", default=DEFAULT_OPENAI_BASE_URL)

  @staticmethod
  def get_openai_api_key() -> str:
    return ENV.get("LLM_OPENAI_API_KEY") or ENV.get("LLM_OPENROUTER_API_KEY")

  @staticmethod
  def get_openai_model() -> str:
    return ENV.get("LLM_OPENAI_MODEL", default=DEFAULT_OPENAI_MODEL) or DEFAULT_OPENAI_MODEL

  @staticmethod
  def get_database_url() -> str:
    return ENV.get("DATABASE_URL", required=True)

  @staticmethod
  def get_models_dir() -> str:
    path = ENV.get("LLM_LOCAL_MODELS_DIR", required=True)

    if not os.path.exists(path):
      raise ValueError(f"Models directory {path} does not exist.")

    return path

  @staticmethod
  def get_model_path() -> str:
    name =  ENV.get("LLM_LOCAL_MODEL_NAME", required=True)
    path = os.path.join(ENV.get_models_dir(), name, "model.gguf")

    if not os.path.exists(path):
      raise ValueError(f"Model {name} does not exist in models directory.")

    return path

  @staticmethod
  def get_api_host() -> str:
    value = (ENV.get("API_HOST", default=DEFAULT_API_HOST) or DEFAULT_API_HOST).strip()
    return value or DEFAULT_API_HOST

  @staticmethod
  def get_api_port() -> int:
    raw = (ENV.get("API_PORT", default=str(DEFAULT_API_PORT)) or str(DEFAULT_API_PORT)).strip()
    try:
      port = int(raw)
    except ValueError:
      raise ValueError(f"API_PORT must be an integer between 1 and 65535 (got {raw!r}).")
    if not 1 <= port <= 65535:
      raise ValueError(f"API_PORT must be an integer between 1 and 65535 (got {raw!r}).")
    return port

  @staticmethod
  def get_system_prompt(default: str) -> str:
    path = ENV.get("SYSTEM_PROMPT_PATH", default=None)

    if path:
      if not os.path.exists(path):
        raise ValueError(f"System prompt file {path} does not exist.")
      with open(path, "r", encoding="utf-8") as f:
        return f.read()

    return default
