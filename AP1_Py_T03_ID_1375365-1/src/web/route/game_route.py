"""Контроллер Flask для ходов игрока."""

import json
from typing import Any
from uuid import UUID

from flask import Blueprint, Response, jsonify, request

from domain.service.game_service import GameService
from web.mapper.game_mapper import WebGameMapper
from web.model.current_game_dto import CurrentGameDto
from web.model.error_response import ErrorResponse
from web.model.game_field_dto import GameFieldDto


def _read_board(payload: dict[str, Any]) -> Any:
    """Прочитать основной ключ ``board`` или документированный псевдоним ``field``."""
    board = payload.get("board", payload.get("field"))
    if isinstance(board, dict):
        return board.get("cells")
    return board


def _game_json_response(dto: CurrentGameDto) -> Response:
    """Вывести каждую строку поля на отдельной строке, сохранив корректный JSON."""
    rendered_rows = ",\n".join(
        f"    {json.dumps(row, ensure_ascii=False)}" for row in dto.field.cells
    )
    rendered_id = json.dumps(dto.game_id, ensure_ascii=False)
    body = (
        "{\n"
        f'  "id": {rendered_id},\n'
        '  "board": [\n'
        f"{rendered_rows}\n"
        "  ]\n"
        "}\n"
    )
    return Response(body, status=200, mimetype="application/json")


def _game_curl_response(dto: CurrentGameDto, base_url: str) -> Response:
    """Вернуть готовую для копирования команду отправки следующего хода."""
    rendered_rows = ",\n".join(
        f"      {json.dumps(row, ensure_ascii=False)}" for row in dto.field.cells
    )
    command = (
        "curl -i -X POST \\\n"
        f'  "{base_url}?format=curl" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        "  -d '{\n"
        f'    "id": {json.dumps(dto.game_id, ensure_ascii=False)},\n'
        '    "board": [\n'
        f"{rendered_rows}\n"
        "    ]\n"
        "  }'\n"
    )
    return Response(command, status=200, mimetype="text/plain")


def create_game_blueprint(service: GameService, mapper: WebGameMapper) -> Blueprint:
    """Создать контроллер с зависимостями, предоставленными DI-контейнером."""
    blueprint = Blueprint("game", __name__)

    @blueprint.post("/game/<uuid:game_id>")
    def make_move(game_id: UUID) -> tuple[Response, int]:
        """Принять один ход игрока и вернуть игру после ответного хода компьютера."""
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            error = ErrorResponse("INVALID_JSON", "Тело запроса должно быть JSON-объектом")
            return jsonify(error.to_dict()), 400

        body_id = payload.get("id", payload.get("uuid"))
        if body_id is None:
            error = ErrorResponse("MISSING_ID", "В теле запроса отсутствует поле id")
            return jsonify(error.to_dict()), 400
        try:
            parsed_body_id = UUID(str(body_id))
        except (ValueError, AttributeError, TypeError):
            error = ErrorResponse("INVALID_GAME", "Поле id должно содержать корректный UUID")
            return jsonify(error.to_dict()), 400
        if parsed_body_id != game_id:
            error = ErrorResponse("ID_MISMATCH", "UUID в адресе и в теле запроса должны совпадать")
            return jsonify(error.to_dict()), 400

        board = _read_board(payload)
        if board is None:
            error = ErrorResponse("MISSING_BOARD", "В теле запроса отсутствует поле board")
            return jsonify(error.to_dict()), 400

        try:
            dto = CurrentGameDto(game_id=str(parsed_body_id), field=GameFieldDto(cells=board))
            domain_game = mapper.to_domain(dto)
            updated_game = service.process_player_turn(domain_game)
            response_dto = mapper.to_dto(updated_game)
        except ValueError as error:
            response_error = ErrorResponse("INVALID_GAME", str(error))
            return jsonify(response_error.to_dict()), 400

        if request.args.get("format") == "curl":
            return _game_curl_response(response_dto, request.base_url), 200
        return _game_json_response(response_dto), 200

    return blueprint
