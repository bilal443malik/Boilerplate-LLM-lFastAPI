import pytest

from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_register_and_authenticate_user(test_session):
    service = AuthService(UserRepository(test_session))
    user = await service.register_user(
        email="user@example.com",
        password="Password123",
        full_name="Test User",
    )
    token = await service.authenticate_user(email="user@example.com", password="Password123")
    assert user.email == "user@example.com"
    assert token
