"""Веб-представление текущей игры."""

from dataclasses import dataclass

from web.model.game_field_dto import GameFieldDto


@dataclass(slots=True)
class CurrentGameDto:
    """DTO, содержащий только совместимые с JSON примитивные значения."""

    game_id: str
    field: GameFieldDto
