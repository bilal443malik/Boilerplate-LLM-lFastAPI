from app.core.exceptions import AuthenticationError, AppException
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def register_user(self, *, email: str, password: str, full_name: str | None) -> User:
        existing_user = await self.repository.get_by_email(email)
        if existing_user:
            raise AppException("A user with this email already exists.", status_code=409)

        return await self.repository.create(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            role="user",
        )

    async def authenticate_user(self, *, email: str, password: str) -> str:
        user = await self.repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password.")
        return create_access_token(str(user.id))
