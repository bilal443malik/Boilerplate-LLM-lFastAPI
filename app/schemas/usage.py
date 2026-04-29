from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class UsageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider: str
    model: str
    request_id: str
    user_id: int | None = None
    endpoint: str | None = None
    prompt_text: str
    response_text: str | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    input_cost: Decimal | None = None
    output_cost: Decimal | None = None
    total_cost: Decimal | None = None
    currency: str
    latency_ms: int | None = None
    status: str
    error_message: str | None = None
    created_at: datetime


class UsageListResponse(BaseModel):
    items: list[UsageResponse]
    total_cost: Decimal
    total_tokens: int


class UsageSummaryItem(BaseModel):
    provider: str
    model: str
    usage_date: date
    request_count: int
    total_tokens: int
    total_cost: Decimal
