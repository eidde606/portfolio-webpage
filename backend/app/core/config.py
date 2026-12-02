from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://portfolio:local-development-only@127.0.0.1:55432/portfolio"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"
    rate_limit_hash_secret: SecretStr = SecretStr(
        "local-development-only-change-before-deploy"
    )
    cors_allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_daily_requests_per_client: int = Field(default=8, ge=1, le=100)
    max_daily_requests_total: int = Field(default=80, ge=1, le=1000)
    max_output_tokens: int = Field(default=350, ge=100, le=1000)
    retrieval_limit: int = Field(default=5, ge=1, le=10)
    min_similarity_score: float = Field(default=0.35, ge=0, le=1)
    request_timeout_seconds: float = Field(default=20, gt=0, le=60)

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.app_env.lower() == "production":
            secret = self.rate_limit_hash_secret.get_secret_value()
            if len(secret) < 32 or secret.startswith("local-development-only"):
                raise ValueError(
                    "Production requires a unique rate-limit hash secret "
                    "of at least 32 characters."
                )
            database_url = urlsplit(self.database_url)
            if database_url.scheme != "postgresql+psycopg" or database_url.hostname in {
                "127.0.0.1",
                "localhost",
                "::1",
            }:
                raise ValueError("Production requires a configured database URL.")
            if (
                not self.openai_api_key
                or not self.openai_api_key.get_secret_value().strip()
            ):
                raise ValueError("Production requires an OpenAI API key.")
            if not self.allowed_origins:
                raise ValueError("Production requires an explicit CORS origin.")
            for origin in self.allowed_origins:
                parsed_origin = urlsplit(origin)
                if (
                    parsed_origin.scheme != "https"
                    or not parsed_origin.hostname
                    or parsed_origin.path
                    or parsed_origin.query
                    or parsed_origin.fragment
                ):
                    raise ValueError(
                        "Production CORS origins must be HTTPS origins without a path."
                    )
        return self

    @property
    def allowed_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
