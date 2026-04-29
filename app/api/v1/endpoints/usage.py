from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import DBSession, get_current_user
from app.models.user import User
from app.repositories.usage_repository import UsageRepository
from app.schemas.usage import UsageListResponse, UsageResponse, UsageSummaryItem
from app.services.usage_service import UsageService


router = APIRouter()


@router.get("", response_model=UsageListResponse)
async def list_usage(
    session: DBSession,
    _: Annotated[User, Depends(get_current_user)],
    limit: int = Query(default=20, ge=1, le=200),
) -> UsageListResponse:
    repository = UsageRepository(session)
    items = await repository.get_recent(limit=limit)
    return UsageListResponse(
        items=[UsageResponse.model_validate(item) for item in items],
        total_cost=await repository.get_total_cost(),
        total_tokens=await repository.get_total_tokens(),
    )


@router.get("/summary", response_model=list[UsageSummaryItem])
async def usage_summary(
    session: DBSession,
    _: Annotated[User, Depends(get_current_user)],
) -> list[UsageSummaryItem]:
    repository = UsageRepository(session)
    summary = await repository.get_summary_grouped()
    return [UsageSummaryItem(**item) for item in summary]


@router.get("/provider/{provider}", response_model=list[UsageResponse])
async def usage_by_provider(
    provider: str,
    session: DBSession,
    _: Annotated[User, Depends(get_current_user)],
) -> list[UsageResponse]:
    repository = UsageRepository(session)
    items = await repository.get_by_provider(provider=provider.lower())
    return [UsageResponse.model_validate(item) for item in items]


@router.get("/{usage_id}", response_model=UsageResponse)
async def get_usage(
    usage_id: int,
    session: DBSession,
    _: Annotated[User, Depends(get_current_user)],
) -> UsageResponse:
    service = UsageService(UsageRepository(session))
    usage = await service.get_usage(usage_id)
    return UsageResponse.model_validate(usage)
