import time
from datetime import UTC, datetime
from uuid import uuid4

from app.core.exceptions import LLMProviderError, NotFoundError
from app.models.llm_usage import LLMUsage
from app.repositories.usage_repository import UsageRepository
from app.schemas.llm import LLMChatRequest
from app.services.llm.factory import get_llm_provider


class UsageService:
    def __init__(self, repository: UsageRepository):
        self.repository = repository

    async def run_chat(self, request: LLMChatRequest, auth_user_id: int | None) -> dict:
        provider = get_llm_provider()
        request_id = str(uuid4())
        started = time.perf_counter()
        try:
            response = await provider.generate_response(
                prompt=request.prompt,
                messages=request.messages,
                model=request.model,
            )
            latency_ms = round((time.perf_counter() - started) * 1000)
            response["latency_ms"] = latency_ms
            response["request_id"] = request_id
            usage = LLMUsage(
                provider=response["provider"],
                model=response["model"],
                request_id=request_id,
                user_id=auth_user_id or request.user_id,
                endpoint=request.endpoint,
                prompt_text=request.prompt,
                response_text=response["output_text"],
                input_tokens=response["input_tokens"],
                output_tokens=response["output_tokens"],
                total_tokens=response["total_tokens"],
                input_cost=response.get("input_cost"),
                output_cost=response.get("output_cost"),
                total_cost=response["estimated_cost"],
                currency=response.get("currency", "USD"),
                latency_ms=latency_ms,
                status="success",
                error_message=None,
                created_at=response.get("created_at", datetime.now(UTC)),
            )
            await self.repository.create(usage)
            return response
        except Exception as exc:
            latency_ms = round((time.perf_counter() - started) * 1000)
            usage = LLMUsage(
                provider=provider.provider_name,
                model=request.model or provider.default_model,
                request_id=request_id,
                user_id=auth_user_id or request.user_id,
                endpoint=request.endpoint,
                prompt_text=request.prompt,
                response_text=None,
                input_tokens=None,
                output_tokens=None,
                total_tokens=None,
                input_cost=None,
                output_cost=None,
                total_cost=None,
                currency="USD",
                latency_ms=latency_ms,
                status="failed",
                error_message=str(exc),
            )
            await self.repository.create(usage)
            if isinstance(exc, LLMProviderError):
                raise
            raise LLMProviderError(str(exc)) from exc

    async def get_usage(self, usage_id: int) -> LLMUsage:
        usage = await self.repository.get_by_id(usage_id)
        if not usage:
            raise NotFoundError("Usage record not found.")
        return usage
