"""HTTP API текущих игр."""

import json
from typing import Any
from uuid import UUID
from flask import Blueprint, Response, g, jsonify, request
from domain.model.game_field import GameField
from domain.service.game_service import GameService
from web.mapper.game_mapper import WebGameMapper
from web.model.error_response import ErrorResponse


def _read_board(payload: dict[str, Any]) -> Any:
    board = payload.get("board", payload.get("field"))
    return board.get("cells") if isinstance(board, dict) else board


def _matrix_json_response(payload: dict[str, object], status: int = 200) -> Response:
    """Вернуть JSON, сохранив каждую строку игрового поля на одной строке."""
    marker = "__TIC_TAC_TOE_BOARD__"
    board = payload.get("board", [])
    rendered_payload = dict(payload)
    rendered_payload["board"] = marker

    rendered_rows = ",\n".join(
        f"    {json.dumps(row, ensure_ascii=False)}" for row in board
    )
    rendered_board = f"[\n{rendered_rows}\n  ]"
    body = json.dumps(rendered_payload, ensure_ascii=False, indent=2)
    body = body.replace(json.dumps(marker), rendered_board) + "\n"
    return Response(body, status=status, mimetype="application/json")


def create_game_blueprint(service: GameService, mapper: WebGameMapper) -> Blueprint:
    blueprint = Blueprint("game", __name__)

    def game_response(game: object, status: int = 200) -> Response:
        return _matrix_json_response(mapper.to_dict(mapper.to_dto(game)), status)

    def parse_field(game_id: UUID) -> GameField:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            raise ValueError("Тело запроса должно быть JSON-объектом")
        board = _read_board(payload)
        if board is not None:
            body_id = payload.get("id", payload.get("uuid"))
            if body_id is not None and UUID(str(body_id)) != game_id:
                raise ValueError("UUID в адресе и теле запроса должны совпадать")
            return GameField.from_rows(board)
        # вместо полного поля клиент может передать координаты одного хода
        row, column = payload.get("row"), payload.get("column")
        if type(row) is not int or type(column) is not int:
            raise ValueError("Передайте board либо целые row и column")
        current = service.get_game(game_id)
        if current is None:
            raise LookupError("Игра не найдена")
        return current.field.with_move(row, column, current.mark_for(g.user_id))

    @blueprint.post("/games")
    def create_game():
        payload = request.get_json(silent=True)
        if payload is None:
            if request.get_data(cache=True).strip():
                return jsonify(ErrorResponse("INVALID_JSON", "Ожидается JSON-объект").to_dict()), 400
            payload = {}
        if not isinstance(payload, dict):
            return jsonify(ErrorResponse("INVALID_JSON", "Ожидается JSON-объект").to_dict()), 400
        opponent = payload.get("opponent")
        computer_option = payload.get("computer")
        if opponent is not None and opponent not in ("computer", "user"):
            return jsonify(ErrorResponse("INVALID_GAME_TYPE", "opponent: computer или user").to_dict()), 400
        if computer_option is not None and type(computer_option) is not bool:
            return jsonify(ErrorResponse("INVALID_GAME_TYPE", "computer должен быть bool").to_dict()), 400
        opponent_computer = None if opponent is None else opponent == "computer"
        if (
            opponent_computer is not None
            and computer_option is not None
            and opponent_computer != computer_option
        ):
            return jsonify(ErrorResponse(
                "INVALID_GAME_TYPE",
                "Поля opponent и computer противоречат друг другу",
            ).to_dict()), 400
        computer_game = (
            computer_option
            if computer_option is not None
            else opponent_computer if opponent_computer is not None else True
        )
        return game_response(service.create_game(g.user_id, computer_game), 201)

    @blueprint.get("/games")
    def available_games():
        games = [mapper.to_dict(mapper.to_dto(game)) for game in service.list_available_games()]
        return jsonify(games), 200

    @blueprint.get("/games/<uuid:game_id>")
    def get_game(game_id: UUID):
        game = service.get_game(game_id)
        if game is None:
            return jsonify(ErrorResponse("GAME_NOT_FOUND", "Игра не найдена").to_dict()), 404
        return game_response(game)

    @blueprint.post("/games/<uuid:game_id>/join")
    def join_game(game_id: UUID):
        try:
            return game_response(service.join_game(game_id, g.user_id))
        except LookupError as error:
            return jsonify(ErrorResponse("GAME_NOT_FOUND", str(error)).to_dict()), 404
        except ValueError as error:
            return jsonify(ErrorResponse("INVALID_GAME", str(error)).to_dict()), 409

    def handle_move(game_id: UUID):
        try:
            field = parse_field(game_id)
            return game_response(service.make_move(game_id, g.user_id, field))
        except LookupError as error:
            return jsonify(ErrorResponse("GAME_NOT_FOUND", str(error)).to_dict()), 404
        except (ValueError, TypeError) as error:
            return jsonify(ErrorResponse("INVALID_GAME", str(error)).to_dict()), 400

    blueprint.add_url_rule("/game/<uuid:game_id>", "update_game", handle_move,
                           methods=["POST"])
    return blueprint
