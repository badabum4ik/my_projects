"""Явное преобразование между доменным слоем и источником данных."""

from uuid import UUID

from datasource.mapper.game_field_mapper import DatasourceGameFieldMapper
from datasource.model.current_game_entity import CurrentGameEntity
from datasource.model.game_field_entity import GameFieldEntity
from domain.model.current_game import CurrentGame, GameState


class DatasourceGameMapper:
    """Отделить детали хранения данных от бизнес-модели."""

    @staticmethod
    def to_entity(game: CurrentGame) -> CurrentGameEntity:
        """Преобразовать доменную игру в форму для хранения."""
        field = DatasourceGameFieldMapper.to_entity(game.field)
        return CurrentGameEntity(
            game_id=game.game_id,
            board=field.cells,
            player_x_id=game.player_x_id,
            player_o_id=game.player_o_id,
            computer_game=game.computer_game,
            state=game.state.value,
            turn_user_id=game.turn_user_id,
            winner_user_id=game.winner_user_id,
        )

    @staticmethod
    def to_domain(entity: CurrentGameEntity) -> CurrentGame:
        """Преобразовать сохранённую сущность обратно в проверенную доменную игру."""
        field = DatasourceGameFieldMapper.to_domain(GameFieldEntity(cells=entity.board))
        return CurrentGame(
            game_id=entity.game_id if isinstance(entity.game_id, UUID) else UUID(entity.game_id),
            field=field,
            player_x_id=entity.player_x_id,
            player_o_id=entity.player_o_id,
            computer_game=entity.computer_game,
            state=GameState(entity.state),
            turn_user_id=entity.turn_user_id,
            winner_user_id=entity.winner_user_id,
        )
