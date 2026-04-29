import time

from google.genai import Client
from google.genai.types import GenerateContentConfig

from app.core.config import get_settings
from app.core.exceptions import LLMProviderError
from app.schemas.llm import ChatMessage
from app.services.llm.base import BaseLLMProvider
from app.services.llm.cost_calculator import calculate_cost


class GeminiProvider(BaseLLMProvider):
    provider_name = "gemini"

    def __init__(self) -> None:
        settings = get_settings()
        self.default_model = settings.gemini_model
        self.client = Client(api_key=settings.gemini_api_key)

    async def generate_response(
        self,
        *,
        prompt: str,
        messages: list[ChatMessage],
        model: str | None = None,
    ) -> dict:
        selected_model = model or self.default_model
        started = time.perf_counter()
        try:
            content = [message.content for message in messages]
            content.append(prompt)
            response = await self.client.aio.models.generate_content(
                model=selected_model,
                contents=content,
                config=GenerateContentConfig(),
            )
            usage = getattr(response, "usage_metadata", None)
            input_tokens = getattr(usage, "prompt_token_count", None)
            output_tokens = getattr(usage, "candidates_token_count", None)
            total_tokens = getattr(usage, "total_token_count", None)
            input_cost, output_cost, total_cost = calculate_cost(
                self.provider_name,
                selected_model,
                input_tokens,
                output_tokens,
            )
            return self.normalized_response(
                provider=self.provider_name,
                model=selected_model,
                prompt=prompt,
                output_text=response.text or "",
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=total_cost,
                input_cost=input_cost,
                output_cost=output_cost,
                latency_ms=round((time.perf_counter() - started) * 1000),
            )
        except Exception as exc:
            raise LLMProviderError(f"Gemini request failed: {exc}") from exc
