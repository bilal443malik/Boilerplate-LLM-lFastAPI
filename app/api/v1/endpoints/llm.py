from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import DBSession, get_current_user
from app.models.user import User
from app.schemas.llm import LLMChatRequest, LLMChatResponse
from app.services.usage_service import UsageService
from app.repositories.usage_repository import UsageRepository


router = APIRouter()


@router.post("/chat", response_model=LLMChatResponse)
async def chat(
    request: LLMChatRequest,
    session: DBSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> LLMChatResponse:
    service = UsageService(UsageRepository(session))
    response = await service.run_chat(request, current_user.id)
    return LLMChatResponse(**response)
