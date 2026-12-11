"""Доменная модель пользователя."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class User:
    """Публичные сведения о пользователе и внутренний хеш пароля."""

    user_id: UUID
    login: str
    password_hash: str
