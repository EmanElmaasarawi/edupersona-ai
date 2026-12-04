from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    llm_provider: Literal["mock", "groq"] = "mock"
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-120b"
    groq_timeout_seconds: float = 30
    retriever: Literal["keyword", "chroma"] = "keyword"
    chroma_dir: str = ".chroma"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    top_k: int = 3
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    rate_limit_requests: int = 15
    rate_limit_window_seconds: int = 60
    max_body_bytes: int = 10_000
    log_level: str = "INFO"
    lessons_dir: Path = BASE_DIR / "data" / "lessons"

    @model_validator(mode="after")
    def require_key(self):
        if self.llm_provider == "groq" and not self.groq_api_key.get_secret_value():
            raise ValueError("GROQ_API_KEY is required when LLM_PROVIDER=groq")
        return self

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
