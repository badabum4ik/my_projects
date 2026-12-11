"""Доменные контракты хранилищ."""

from domain.repository.game_repository import GameRepository
from domain.repository.user_repository import UserRepository

__all__ = ["GameRepository", "UserRepository"]
