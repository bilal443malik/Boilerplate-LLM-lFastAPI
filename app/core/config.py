from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


SupportedProvider = Literal["openai", "xai", "gemini", "anthropic"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="FastAPI LLM Boilerplate", alias="APP_NAME")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"],
        alias="CORS_ORIGINS",
    )

    database_url: str = Field(..., alias="DATABASE_URL")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="postgres", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="llm_boilerplate", alias="POSTGRES_DB")

    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(
        default=60,
        alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES",
    )

    llm_provider: str = Field(default="openai", alias="LLM_PROVIDER")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    xai_api_key: str | None = Field(default=None, alias="XAI_API_KEY")
    xai_model: str = Field(default="grok-beta", alias="XAI_MODEL")
    gemini_api_key: str | None = Field(default=None, alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-2.0-flash", alias="GEMINI_MODEL")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-latest",
        alias="ANTHROPIC_MODEL",
    )

    @field_validator("llm_provider", mode="before")
    @classmethod
    def normalize_provider(cls, value: str | None) -> str:
        normalized = (value or "openai").strip().lower()
        if normalized == "grok":
            return "xai"
        if normalized not in {"openai", "xai", "gemini", "anthropic"}:
            return "openai"
        return normalized

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        normalized = value.strip()
        if normalized.startswith("postgresql://") or normalized.startswith("postgres://"):
            raise ValueError(
                "DATABASE_URL must use the async SQLAlchemy driver. "
                "Use 'postgresql+asyncpg://...' instead of 'postgresql://...'."
            )
        if normalized.startswith("postgresql+psycopg2://"):
            raise ValueError(
                "DATABASE_URL cannot use psycopg2 with the async engine. "
                "Use 'postgresql+asyncpg://...'."
            )
        return normalized

    @field_validator("openai_api_key", "xai_api_key", "gemini_api_key", "anthropic_api_key")
    @classmethod
    def clean_api_keys(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @model_validator(mode="after")
    def validate_selected_provider(self) -> "Settings":
        provider_to_key = {
            "openai": self.openai_api_key,
            "xai": self.xai_api_key,
            "gemini": self.gemini_api_key,
            "anthropic": self.anthropic_api_key,
        }
        if not provider_to_key[self.llm_provider]:
            key_name = f"{self.llm_provider.upper()}_API_KEY"
            raise ValueError(
                f"Selected provider '{self.llm_provider}' requires {key_name} but it is missing."
            )
        return self

    @property
    def selected_provider(self) -> SupportedProvider:
        return self.llm_provider  # type: ignore[return-value]


@lru_cache
def get_settings() -> Settings:
    return Settings()
