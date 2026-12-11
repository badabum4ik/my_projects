"""Контракт хранилища пользователей."""

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.user import User


class UserRepository(ABC):
    """Независимый от SQLAlchemy контракт работы с пользователями."""

    @abstractmethod
    def add(self, user: User) -> bool:
        """Сохранить пользователя или вернуть False при занятом логине."""

    @abstractmethod
    def get(self, user_id: UUID) -> User | None:
        """Получить пользователя по UUID."""

    @abstractmethod
    def get_by_login(self, login: str) -> User | None:
        """Получить пользователя по логину."""
