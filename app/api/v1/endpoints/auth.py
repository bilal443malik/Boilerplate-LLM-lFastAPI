from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import DBSession, get_current_user
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthenticatedUser, LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService


router = APIRouter()


@router.post("/register", response_model=UserResponse)
async def register(request: RegisterRequest, session: DBSession) -> UserResponse:
    service = AuthService(UserRepository(session))
    user = await service.register_user(
        email=request.email,
        password=request.password,
        full_name=request.full_name,
    )
    return UserResponse.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, session: DBSession) -> TokenResponse:
    service = AuthService(UserRepository(session))
    access_token = await service.authenticate_user(email=request.email, password=request.password)
    return TokenResponse(access_token=access_token)


@router.get("/me", response_model=AuthenticatedUser)
async def me(current_user: Annotated[User, Depends(get_current_user)]) -> AuthenticatedUser:
    return AuthenticatedUser.model_validate(current_user)
