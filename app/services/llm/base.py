from abc import ABC, abstractmethod
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from app.schemas.llm import ChatMessage


class BaseLLMProvider(ABC):
    provider_name: str
    default_model: str

    @abstractmethod
    async def generate_response(
        self,
        *,
        prompt: str,
        messages: list[ChatMessage],
        model: str | None = None,
    ) -> dict[str, Any]:
        raise NotImplementedError

    @staticmethod
    def normalized_response(
        *,
        provider: str,
        model: str,
        prompt: str,
        output_text: str,
        input_tokens: int | None,
        output_tokens: int | None,
        total_tokens: int | None,
        estimated_cost: Decimal | None,
        latency_ms: int,
        input_cost: Decimal | None = None,
        output_cost: Decimal | None = None,
        currency: str = "USD",
        created_at: datetime | None = None,
    ) -> dict[str, Any]:
        return {
            "provider": provider,
            "model": model,
            "prompt": prompt,
            "output_text": output_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "estimated_cost": estimated_cost,
            "input_cost": input_cost,
            "output_cost": output_cost,
            "currency": currency,
            "latency_ms": latency_ms,
            "created_at": created_at or datetime.now(UTC),
        }
