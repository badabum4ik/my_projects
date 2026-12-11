"""Абстрактный контракт сценариев игры в крестики-нолики"""

from abc import ABC, abstractmethod

from domain.model.current_game import CurrentGame


# Абстрактный класс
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
