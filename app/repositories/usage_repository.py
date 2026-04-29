from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.llm_usage import LLMUsage


class UsageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, usage: LLMUsage) -> LLMUsage:
        self.session.add(usage)
        await self.session.commit()
        await self.session.refresh(usage)
        return usage

    async def get_by_id(self, usage_id: int) -> LLMUsage | None:
        result = await self.session.execute(select(LLMUsage).where(LLMUsage.id == usage_id))
        return result.scalar_one_or_none()

    async def get_recent(self, limit: int = 20) -> Sequence[LLMUsage]:
        result = await self.session.execute(
            select(LLMUsage).order_by(LLMUsage.created_at.desc()).limit(limit)
        )
        return result.scalars().all()

    async def get_by_provider(self, provider: str, limit: int = 50) -> Sequence[LLMUsage]:
        result = await self.session.execute(
            select(LLMUsage)
            .where(LLMUsage.provider == provider)
            .order_by(LLMUsage.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_model(self, model: str, limit: int = 50) -> Sequence[LLMUsage]:
        result = await self.session.execute(
            select(LLMUsage)
            .where(LLMUsage.model == model)
            .order_by(LLMUsage.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_date_range(self, start_date: datetime, end_date: datetime) -> Sequence[LLMUsage]:
        result = await self.session.execute(
            select(LLMUsage)
            .where(LLMUsage.created_at >= start_date, LLMUsage.created_at <= end_date)
            .order_by(LLMUsage.created_at.desc())
        )
        return result.scalars().all()

    async def get_total_cost(self) -> Decimal:
        result = await self.session.execute(select(func.coalesce(func.sum(LLMUsage.total_cost), 0)))
        return Decimal(result.scalar_one())

    async def get_total_tokens(self) -> int:
        result = await self.session.execute(select(func.coalesce(func.sum(LLMUsage.total_tokens), 0)))
        return int(result.scalar_one())

    async def get_summary_grouped(self) -> list[dict]:
        date_bucket = func.date(LLMUsage.created_at)
        result = await self.session.execute(
            select(
                LLMUsage.provider,
                LLMUsage.model,
                date_bucket.label("usage_date"),
                func.count(LLMUsage.id).label("request_count"),
                func.coalesce(func.sum(LLMUsage.total_tokens), 0).label("total_tokens"),
                func.coalesce(func.sum(LLMUsage.total_cost), 0).label("total_cost"),
            )
            .group_by(LLMUsage.provider, LLMUsage.model, date_bucket)
            .order_by(date_bucket.desc())
        )
        return [
            {
                "provider": row.provider,
                "model": row.model,
                "usage_date": row.usage_date,
                "request_count": row.request_count,
                "total_tokens": int(row.total_tokens or 0),
                "total_cost": Decimal(row.total_cost or 0),
            }
            for row in result
        ]
