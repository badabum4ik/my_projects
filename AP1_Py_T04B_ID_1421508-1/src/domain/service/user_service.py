"""Сервис пользователей."""

from uuid import UUID, uuid4
from werkzeug.security import check_password_hash, generate_password_hash
from domain.model.user import User
from domain.repository.user_repository import UserRepository


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def create(self, login: str, password: str) -> bool:
        return self._repository.add(User(uuid4(), login, generate_password_hash(password)))

    def authenticate(self, login: str, password: str) -> UUID | None:
        user = self._repository.get_by_login(login)
        return user.user_id if user and check_password_hash(user.password_hash, password) else None

    def get(self, user_id: UUID) -> User | None:
        return self._repository.get(user_id)
