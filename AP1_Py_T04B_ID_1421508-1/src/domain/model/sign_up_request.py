"""Запрос регистрации, не зависящий от Flask."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SignUpRequest:
    login: str
    password: str
