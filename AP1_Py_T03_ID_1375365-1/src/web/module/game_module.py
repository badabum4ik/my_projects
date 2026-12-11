"""Регистрация контроллеров и общих обработчиков ошибок в формате JSON."""

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from domain.service.game_service import GameService
from web.mapper.game_mapper import WebGameMapper
from web.model.error_response import ErrorResponse
from web.route.game_route import create_game_blueprint


def register_game_module(app: Flask, service: GameService, mapper: WebGameMapper) -> None:
    """Подключить blueprint игры и ошибки фреймворка в формате JSON."""
    app.register_blueprint(create_game_blueprint(service, mapper))

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        response_error = ErrorResponse(
            code=f"HTTP_{error.code}",
            message=error.description,
        )
        return jsonify(response_error.to_dict()), error.code
