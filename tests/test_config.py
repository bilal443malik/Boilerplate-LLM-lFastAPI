import pytest

from app.core.config import Settings


def test_provider_normalization_maps_grok_to_xai():
    settings = Settings(
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        JWT_SECRET_KEY="secret",
        LLM_PROVIDER="GROK",
        XAI_API_KEY="token",
    )
    assert settings.selected_provider == "xai"


def test_missing_selected_provider_key_raises_error():
    with pytest.raises(ValueError):
        Settings(
            DATABASE_URL="sqlite+aiosqlite:///:memory:",
            JWT_SECRET_KEY="secret",
            LLM_PROVIDER="gemini",
        )
