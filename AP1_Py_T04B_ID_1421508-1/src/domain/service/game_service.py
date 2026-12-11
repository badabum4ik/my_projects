"""Абстрактный контракт сценариев игры в крестики-нолики"""

from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.current_game import CurrentGame
from domain.model.game_field import GameField


# контракт отделяет игровые сценарии от конкретной реализации
class GameService(ABC):
    """Операции веб-слоя, не зависящие от Flask и способа хранения данных"""

    @abstractmethod
    def get_next_move(self, game: CurrentGame) -> CurrentGame:
        """Вычислить и вернуть оптимальный следующий ход компьютера"""

    @abstractmethod
    def validate_game(self, game: CurrentGame) -> None:
        """Вызвать ValueError, если переданное состояние игрока недопустимо"""

    @abstractmethod
    def is_game_over(self, game: CurrentGame) -> bool:
        """Вернуть признак победы одной из сторон или заполнения поля"""

    @abstractmethod
    def process_player_turn(self, game: CurrentGame) -> CurrentGame:
        """Атомарно проверить ход, ответить при необходимости, сохранить и вернуть результат"""

    @abstractmethod
    def create_game(self, user_id: UUID, computer_game: bool) -> CurrentGame: ...

    @abstractmethod
    def get_game(self, game_id: UUID) -> CurrentGame | None: ...

    @abstractmethod
    def list_available_games(self) -> list[CurrentGame]: ...

    @abstractmethod
    def join_game(self, game_id: UUID, user_id: UUID) -> CurrentGame: ...

    @abstractmethod
    def make_move(self, game_id: UUID, user_id: UUID, field: GameField) -> CurrentGame: ...
