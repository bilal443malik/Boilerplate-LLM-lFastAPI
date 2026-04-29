import logging

from app.core.config import get_settings
from app.services.llm.anthropic_provider import AnthropicProvider
from app.services.llm.base import BaseLLMProvider
from app.services.llm.gemini_provider import GeminiProvider
from app.services.llm.grok_provider import GrokProvider
from app.services.llm.openai_provider import OpenAIProvider


logger = logging.getLogger(__name__)


def get_llm_provider() -> BaseLLMProvider:
    settings = get_settings()
    provider_name = settings.selected_provider

    providers: dict[str, type[BaseLLMProvider]] = {
        "openai": OpenAIProvider,
        "xai": GrokProvider,
        "gemini": GeminiProvider,
        "anthropic": AnthropicProvider,
    }
    provider_cls = providers.get(provider_name)
    if not provider_cls:
        logger.warning("Invalid LLM provider '%s'. Falling back to OpenAI.", provider_name)
        provider_cls = OpenAIProvider
    return provider_cls()
