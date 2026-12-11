"""Регистрация контроллеров и общих обработчиков ошибок в формате JSON."""

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from domain.service.game_service import GameService
from domain.service.auth_service import AuthService
from domain.service.user_service import UserService
from web.authenticator import UserAuthenticator
from web.mapper.game_mapper import WebGameMapper
from web.mapper.user_mapper import WebUserMapper
from web.model.error_response import ErrorResponse
from web.route.game_route import create_game_blueprint
from web.route.auth_route import create_auth_blueprint
from web.route.user_route import create_user_blueprint


def register_game_module(app: Flask, service: GameService, mapper: WebGameMapper,
                         auth_service: AuthService, user_service: UserService,
                         user_mapper: WebUserMapper) -> None:
    """Подключить blueprint игры и ошибки фреймворка в формате JSON."""
    app.register_blueprint(create_auth_blueprint(auth_service, user_mapper))
    app.register_blueprint(create_game_blueprint(service, mapper))
    app.register_blueprint(create_user_blueprint(user_service, user_mapper))
    UserAuthenticator(auth_service).init_app(app)

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        response_error = ErrorResponse(
            code=f"HTTP_{error.code}",
            message=error.description,
        )
        return jsonify(response_error.to_dict()), error.code
