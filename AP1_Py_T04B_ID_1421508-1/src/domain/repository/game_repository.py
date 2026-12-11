"""Контракт хранилища текущих игр."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from uuid import UUID

from domain.model.current_game import CurrentGame


GameUpdater = Callable[[CurrentGame], CurrentGame]


class GameRepository(ABC):
    """Независимый от SQLAlchemy контракт работы с играми."""

    @abstractmethod
    def save(self, game: CurrentGame) -> None:
        """Сохранить новую или полностью обновлённую игру."""

    @abstractmethod
    def get(self, game_id: UUID) -> CurrentGame | None:
        """Получить игру по UUID."""

    @abstractmethod
    def list_waiting(self) -> list[CurrentGame]:
        """Получить игры, ожидающие второго пользователя."""

    @abstractmethod
    def update(self, game_id: UUID, updater: GameUpdater) -> CurrentGame | None:
        """Атомарно заблокировать, изменить и сохранить одну игру."""
