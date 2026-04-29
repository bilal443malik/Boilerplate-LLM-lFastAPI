import time

from anthropic import AsyncAnthropic

from app.core.config import get_settings
from app.core.exceptions import LLMProviderError
from app.schemas.llm import ChatMessage
from app.services.llm.base import BaseLLMProvider
from app.services.llm.cost_calculator import calculate_cost


class AnthropicProvider(BaseLLMProvider):
    provider_name = "anthropic"

    def __init__(self) -> None:
        settings = get_settings()
        self.default_model = settings.anthropic_model
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)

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
            anthropic_messages = [{"role": message.role, "content": message.content} for message in messages]
            anthropic_messages.append({"role": "user", "content": prompt})
            response = await self.client.messages.create(
                model=selected_model,
                max_tokens=1024,
                messages=anthropic_messages,
            )
            input_tokens = getattr(response.usage, "input_tokens", None)
            output_tokens = getattr(response.usage, "output_tokens", None)
            total_tokens = (
                (input_tokens or 0) + (output_tokens or 0)
                if input_tokens is not None and output_tokens is not None
                else None
            )
            input_cost, output_cost, total_cost = calculate_cost(
                self.provider_name,
                selected_model,
                input_tokens,
                output_tokens,
            )
            output_text = ""
            if response.content:
                output_text = "".join(
                    block.text for block in response.content if getattr(block, "type", None) == "text"
                )
            return self.normalized_response(
                provider=self.provider_name,
                model=selected_model,
                prompt=prompt,
                output_text=output_text,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                estimated_cost=total_cost,
                input_cost=input_cost,
                output_cost=output_cost,
                latency_ms=round((time.perf_counter() - started) * 1000),
            )
        except Exception as exc:
            raise LLMProviderError(f"Anthropic request failed: {exc}") from exc
