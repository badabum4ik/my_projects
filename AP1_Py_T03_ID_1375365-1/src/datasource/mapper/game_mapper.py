"""Явное преобразование между доменным слоем и источником данных."""

from uuid import UUID

from datasource.model.current_game_entity import CurrentGameEntity
from datasource.model.game_field_entity import GameFieldEntity
from domain.model.current_game import CurrentGame
from domain.model.game_field import GameField


class DatasourceGameMapper:
    """Отделить детали хранения данных от бизнес-модели."""

    @staticmethod
    def to_entity(game: CurrentGame) -> CurrentGameEntity:
        """Преобразовать доменную игру в форму для хранения."""
        field_entity = GameFieldEntity(cells=game.field.cells)
        return CurrentGameEntity(game_id=str(game.game_id), field=field_entity)

    @staticmethod
    def to_domain(entity: CurrentGameEntity) -> CurrentGame:
        """Преобразовать сохранённую сущность обратно в проверенную доменную игру."""
        field = GameField(cells=entity.field.cells)
        return CurrentGame(game_id=UUID(entity.game_id), field=field)
