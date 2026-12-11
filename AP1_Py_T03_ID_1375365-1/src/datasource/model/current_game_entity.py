"""Представление текущей игры в источнике данных."""

from dataclasses import dataclass

from datasource.model.game_field_entity import GameFieldEntity


@dataclass(frozen=True, slots=True)
class CurrentGameEntity:
    """Сохранённая игра; на границе источника данных UUID преобразуется в строку."""

    game_id: str
    field: GameFieldEntity
