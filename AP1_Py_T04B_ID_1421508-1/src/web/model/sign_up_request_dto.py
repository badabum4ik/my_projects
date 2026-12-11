"""Веб-модель запроса регистрации."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SignUpRequestDto:
    login: object
    password: object
