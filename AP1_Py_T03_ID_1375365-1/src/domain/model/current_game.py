"""Доменная модель одной текущей игры"""

from dataclasses import dataclass
from uuid import UUID

from domain.model.game_field import GameField


@dataclass(frozen=True, slots=True)
class CurrentGame:
    """Идентификатор игры вместе с её текущим полем"""

    game_id: UUID
    field: GameField
