import time

from openai import AsyncOpenAI

from app.core.config import get_settings
from app.core.exceptions import LLMProviderError
from app.schemas.llm import ChatMessage
from app.services.llm.base import BaseLLMProvider
from app.services.llm.cost_calculator import calculate_cost


class GrokProvider(BaseLLMProvider):
    provider_name = "xai"

    def __init__(self) -> None:
        settings = get_settings()
        self.default_model = settings.xai_model
        self.client = AsyncOpenAI(
            api_key=settings.xai_api_key,
            base_url="https://api.x.ai/v1",
        )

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
            chat_messages = [{"role": "user", "content": prompt}]
            chat_messages.extend(message.model_dump() for message in messages)
            response = await self.client.chat.completions.create(
                model=selected_model,
                messages=chat_messages,
            )
            choice = response.choices[0]
            usage = response.usage
            input_cost, output_cost, total_cost = calculate_cost(
                self.provider_name,
                selected_model,
                getattr(usage, "prompt_tokens", None),
                getattr(usage, "completion_tokens", None),
            )
            return self.normalized_response(
                provider=self.provider_name,
                model=selected_model,
                prompt=prompt,
                output_text=choice.message.content or "",
                input_tokens=getattr(usage, "prompt_tokens", None),
                output_tokens=getattr(usage, "completion_tokens", None),
                total_tokens=getattr(usage, "total_tokens", None),
                estimated_cost=total_cost,
                input_cost=input_cost,
                output_cost=output_cost,
                latency_ms=round((time.perf_counter() - started) * 1000),
            )
        except Exception as exc:
            raise LLMProviderError(f"xAI request failed: {exc}") from exc
