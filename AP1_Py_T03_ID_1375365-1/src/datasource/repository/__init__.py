"""Абстракции репозиториев и их реализации в памяти."""

from datasource.repository.game_repository import GameRepository
from datasource.repository.game_storage import GameStorage
from datasource.repository.in_memory_game_repository import InMemoryGameRepository

__all__ = ["GameRepository", "GameStorage", "InMemoryGameRepository"]
