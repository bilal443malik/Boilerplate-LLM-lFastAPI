from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str = Field(description="Example: system, user, assistant")
    content: str


class LLMChatRequest(BaseModel):
    prompt: str
    messages: list[ChatMessage] = Field(default_factory=list)
    model: str | None = None
    user_id: int | None = None
    endpoint: str | None = None


class LLMChatResponse(BaseModel):
    provider: str
    model: str
    prompt: str
    output_text: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    estimated_cost: Decimal | None = None
    latency_ms: int
    created_at: datetime
    request_id: str
