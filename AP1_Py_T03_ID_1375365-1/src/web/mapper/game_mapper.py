"""Явное преобразование между веб-слоем и доменным слоем."""

from uuid import UUID

from domain.model.current_game import CurrentGame
from domain.model.game_field import GameField
from web.model.current_game_dto import CurrentGameDto
from web.model.game_field_dto import GameFieldDto


class WebGameMapper:
    """Преобразовывать непроверенные JSON DTO и безопасные доменные объекты."""

    @staticmethod
    def to_domain(dto: CurrentGameDto) -> CurrentGame:
        """Разобрать UUID, проверить и скопировать переданную матрицу."""
        try:
            game_id = UUID(dto.game_id)
        except (ValueError, AttributeError, TypeError) as error:
            raise ValueError("Поле id должно содержать корректный UUID") from error
        field = GameField.from_rows(dto.field.cells)
        return CurrentGame(game_id=game_id, field=field)

    @staticmethod
    def to_dto(game: CurrentGame) -> CurrentGameDto:
        """Преобразовать неизменяемый доменный объект в DTO для JSON."""
        field_dto = GameFieldDto(cells=game.field.to_rows())
        return CurrentGameDto(game_id=str(game.game_id), field=field_dto)

    @staticmethod
    def to_dict(dto: CurrentGameDto) -> dict[str, object]:
        """Сформировать публичный JSON-контракт."""
        return {"id": dto.game_id, "board": dto.field.cells}
