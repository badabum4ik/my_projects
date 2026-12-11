"""Явное преобразование между веб-слоем и доменным слоем."""

from uuid import UUID

from domain.model.current_game import CurrentGame, GameState
from domain.model.game_field import GameField
from web.model.current_game_dto import CurrentGameDto
from web.model.game_field_dto import GameFieldDto


class WebGameMapper:
    """Преобразовывать непроверенные JSON DTO и безопасные доменные объекты."""

    @staticmethod
    def to_domain(dto: CurrentGameDto) -> CurrentGame:
        """Разобрать UUID и полностью преобразовать DTO текущей игры."""
        try:
            game_id = UUID(dto.game_id)
            player_x_id = UUID(dto.player_x_id) if dto.player_x_id else None
            player_o_id = UUID(dto.player_o_id) if dto.player_o_id else None
            turn_user_id = UUID(dto.turn_user_id) if dto.turn_user_id else None
            winner_user_id = UUID(dto.winner_user_id) if dto.winner_user_id else None
            state = GameState(dto.state)
        except (ValueError, AttributeError, TypeError) as error:
            raise ValueError("Игра содержит некорректный UUID или состояние") from error
        field = GameField.from_rows(dto.field.cells)
        return CurrentGame(
            game_id=game_id,
            field=field,
            player_x_id=player_x_id,
            player_o_id=player_o_id,
            computer_game=dto.computer_game,
            state=state,
            turn_user_id=turn_user_id,
            winner_user_id=winner_user_id,
        )

    @staticmethod
    def to_dto(game: CurrentGame) -> CurrentGameDto:
        """Преобразовать неизменяемый доменный объект в DTO для JSON."""
        field_dto = GameFieldDto(cells=game.field.to_rows())
        return CurrentGameDto(
            game_id=str(game.game_id), field=field_dto, state=game.state.value,
            player_x_id=str(game.player_x_id) if game.player_x_id else None,
            player_o_id=str(game.player_o_id) if game.player_o_id else None,
            computer_game=game.computer_game,
            turn_user_id=str(game.turn_user_id) if game.turn_user_id else None,
            winner_user_id=str(game.winner_user_id) if game.winner_user_id else None,
        )

    @staticmethod
    def to_dict(dto: CurrentGameDto) -> dict[str, object]:
        """Сформировать публичный JSON-контракт."""
        marks: dict[str, str] = {}
        if dto.player_x_id:
            marks[dto.player_x_id] = "X"
        if dto.player_o_id:
            marks[dto.player_o_id] = "O"
        elif dto.computer_game:
            marks["computer"] = "O"
        return {
            "id": dto.game_id, "board": dto.field.cells, "state": dto.state,
            "players": {"1": dto.player_x_id, "2": dto.player_o_id},
            "marks": marks,
            "computer_game": dto.computer_game, "turn_user_id": dto.turn_user_id,
            "winner_user_id": dto.winner_user_id,
        }
