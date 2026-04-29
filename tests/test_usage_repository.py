from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.models.llm_usage import LLMUsage
from app.repositories.usage_repository import UsageRepository


@pytest.mark.asyncio
async def test_usage_repository_queries(test_session):
    repository = UsageRepository(test_session)
    created = await repository.create(
        LLMUsage(
            provider="openai",
            model="gpt-4o-mini",
            request_id="req-1",
            prompt_text="Hello",
            response_text="Hi",
            input_tokens=1,
            output_tokens=2,
            total_tokens=3,
            input_cost=Decimal("0.1"),
            output_cost=Decimal("0.2"),
            total_cost=Decimal("0.3"),
            currency="USD",
            latency_ms=10,
            status="success",
            created_at=datetime.now(UTC),
        )
    )
    assert created.id is not None
    assert await repository.get_total_tokens() == 3
    assert await repository.get_total_cost() == Decimal("0.300000")
