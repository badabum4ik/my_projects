"""Преобразование игрового поля между domain и datasource."""

from datasource.model.game_field_entity import GameFieldEntity
from domain.model.game_field import GameField


class DatasourceGameFieldMapper:
    @staticmethod
    def to_entity(field: GameField) -> GameFieldEntity:
        return GameFieldEntity(cells=field.to_rows())

    @staticmethod
    def to_domain(entity: GameFieldEntity) -> GameField:
        return GameField.from_rows(entity.cells)
