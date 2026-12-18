import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "anthropic/claude-haiku-5.5"


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


@dataclass(frozen=True)
class Settings:
    llm_api_key: str
    llm_base_url: str
    llm_model: str
    llm_json_mode: str
    llm_timeout_s: float
    demo_mode: bool


@lru_cache
def get_settings() -> Settings:
    load_env_file(ROOT / ".env")
    env = os.environ.get
    return Settings(
        llm_api_key=env("LLM_API_KEY", ""),
        llm_base_url=env("LLM_BASE_URL") or DEFAULT_BASE_URL,
        llm_model=env("LLM_MODEL") or DEFAULT_MODEL,
        llm_json_mode=env("LLM_JSON_MODE") or "json_schema",
        llm_timeout_s=float(env("LLM_TIMEOUT_S") or 8),
        demo_mode=env("DEMO_MODE", "0") == "1",
    )
