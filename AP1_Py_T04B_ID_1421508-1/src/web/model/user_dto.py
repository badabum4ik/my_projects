"""Публичное веб-представление пользователя."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserDto:
    user_id: str
    login: str
