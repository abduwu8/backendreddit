from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    vector_db_url: str = Field(
        default="http://localhost:8081",
        alias="VECTOR_DB_URL",
    )
    vector_db_timeout_seconds: float = Field(
        default=10.0,
        alias="VECTOR_DB_TIMEOUT_SECONDS",
    )
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_model: str = Field(
        default="llama-3.3-70b-versatile",
        alias="LLM_MODEL",
    )
    llm_timeout_seconds: float = Field(
        default=30.0,
        alias="LLM_TIMEOUT_SECONDS",
    )
    embedding_model: str = Field(
        default="all-MiniLM-L6-v2",
        alias="EMBEDDING_MODEL",
    )
    embedding_dimension: int | None = Field(
        default=None,
        alias="EMBEDDING_DIMENSION",
    )
    environment: Literal["development", "staging", "production"] = Field(
        default="development",
        alias="ENVIRONMENT",
    )
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    cors_origins: str = Field(
        default="chrome-extension://*,http://localhost:5173",
        alias="CORS_ORIGINS",
    )

    @field_validator("vector_db_url", mode="before")
    @classmethod
    def normalize_vector_db_url(cls, value: object) -> object:
        if isinstance(value, str):
            trimmed = value.strip()
            if not trimmed or trimmed.startswith(("http://", "https://")):
                return trimmed
            # host:port (e.g. docker-compose, private network) → http
            host = trimmed.split(":", 1)[0]
            if ":" in trimmed and "." not in host:
                return f"http://{trimmed}"
            # public hostname (e.g. *.onrender.com) → https
            return f"https://{trimmed}"
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
