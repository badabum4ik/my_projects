"""Абстрактный репозиторий, используемый доменным сервисом."""

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.current_game import CurrentGame


class GameRepository(ABC):
    """Интерфейс хранения данных, выраженный только доменными типами."""

    @abstractmethod
    def save(self, game: CurrentGame) -> None:
        """Сохранить текущую игру."""

    @abstractmethod
    def get(self, game_id: UUID) -> CurrentGame | None:
        """Вернуть текущую игру по UUID или None, если она отсутствует."""
