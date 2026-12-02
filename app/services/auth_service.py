from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.core.security import (
    generate_access_token,
    generate_refresh_token,
    hash_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, username: str, email: str, password: str) -> dict:
        if self.repo.get_by_email(email):
            raise ConflictError("Email already registered")
        if self.repo.get_by_username(username):
            raise ConflictError("Username already taken")

        user = User(
            username=username,
            email=email,
            password=hash_password(password),
        )
        user = self.repo.create(user)

        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "access_token": generate_access_token(user.id),
            "refresh_token": generate_refresh_token(user.id),
        }
