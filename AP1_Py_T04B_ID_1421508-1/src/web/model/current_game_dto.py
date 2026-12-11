"""Веб-представление текущей игры."""

from dataclasses import dataclass

from web.model.game_field_dto import GameFieldDto


@dataclass(slots=True)
class CurrentGameDto:
    """DTO, содержащий только совместимые с JSON примитивные значения."""

    game_id: str
    field: GameFieldDto
    state: str = "waiting_for_players"
    player_x_id: str | None = None
    player_o_id: str | None = None
    computer_game: bool = True
    turn_user_id: str | None = None
    winner_user_id: str | None = None
