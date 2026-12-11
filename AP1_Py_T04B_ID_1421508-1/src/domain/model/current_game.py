"""Доменная модель одной текущей игры."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from domain.model.game_field import GameField


class GameState(StrEnum):
    """Все состояния жизненного цикла партии."""

    WAITING_FOR_PLAYERS = "waiting_for_players"
    PLAYER_TURN = "player_turn"
    DRAW = "draw"
    PLAYER_WON = "player_won"
    COMPUTER_WON = "computer_won"


@dataclass(frozen=True, slots=True)
class CurrentGame:
    """Игра, её участники, знаки и вычисляемое состояние."""

    game_id: UUID
    field: GameField
    player_x_id: UUID | None = None
    player_o_id: UUID | None = None
    computer_game: bool = True
    state: GameState = GameState.WAITING_FOR_PLAYERS
    turn_user_id: UUID | None = None
    winner_user_id: UUID | None = None

    def mark_for(self, user_id: UUID) -> int:
        """Вернуть знак пользователя (1/X или 2/O)."""
        if user_id == self.player_x_id:
            return 1
        if user_id == self.player_o_id:
            return 2
        raise ValueError("Пользователь не является участником этой игры")
