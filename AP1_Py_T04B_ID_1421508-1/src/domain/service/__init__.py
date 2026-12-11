"""Независимый от фреймворка контракт сервиса."""

from domain.service.auth_service import AuthService
from domain.service.game_service import GameService
from domain.service.game_service_impl import GameServiceImpl
from domain.service.user_service import UserService

__all__ = ["AuthService", "GameService", "GameServiceImpl", "UserService"]
