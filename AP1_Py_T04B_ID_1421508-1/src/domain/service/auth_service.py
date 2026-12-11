"""Регистрация и HTTP Basic-аутентификация."""

import base64
import binascii
from uuid import UUID
from domain.model.sign_up_request import SignUpRequest
from domain.service.user_service import UserService


class AuthService:
    def __init__(self, users: UserService) -> None:
        self._users = users

    @staticmethod
    def validate_credentials(login: object, password: object) -> tuple[str, str]:
        if not isinstance(login, str) or not 3 <= len(login.strip()) <= 64:
            raise ValueError("Логин должен содержать от 3 до 64 символов")
        if any(character.isspace() for character in login):
            raise ValueError("Логин не должен содержать пробельные символы")
        if not isinstance(password, str) or not 6 <= len(password) <= 128:
            raise ValueError("Пароль должен содержать от 6 до 128 символов")
        return login, password

    def register(self, request: SignUpRequest) -> bool:
        login, password = self.validate_credentials(request.login, request.password)
        return self._users.create(login, password)

    def authorize(self, authorization: str | None) -> UUID | None:
        if not authorization:
            return None
        encoded = authorization.strip()
        if encoded.lower().startswith("basic "):
            encoded = encoded[6:].strip()
        try:
            login, password = base64.b64decode(encoded, validate=True).decode("utf-8").split(":", 1)
            self.validate_credentials(login, password)
        except (ValueError, UnicodeDecodeError, binascii.Error):
            return None
        return self._users.authenticate(login, password)
