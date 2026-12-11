"""Защита endpoint-ов посредством HTTP Basic authentication."""

from flask import Flask, Response, g, jsonify, request
from domain.service.auth_service import AuthService
from web.model.error_response import ErrorResponse


class UserAuthenticator:
    """До controller-а отклонять запросы с неверными учётными данными."""

    PUBLIC_ENDPOINTS = frozenset({"auth.sign_up", "auth.authorize"})

    def __init__(self, auth_service: AuthService) -> None:
        self._auth_service = auth_service

    def init_app(self, app: Flask) -> None:
        app.before_request(self.authenticate)

    def authenticate(self) -> tuple[Response, int] | None:
        # регистрация и вход доступны без авторизации
        if request.method == "OPTIONS" or request.endpoint in self.PUBLIC_ENDPOINTS:
            return None
        user_id = self._auth_service.authorize(request.headers.get("Authorization"))
        if user_id is None:
            error = ErrorResponse("UNAUTHORIZED", "Требуется корректная Basic-авторизация")
            response = jsonify(error.to_dict())
            response.headers["WWW-Authenticate"] = 'Basic realm="tic-tac-toe"'
            return response, 401
        g.user_id = user_id
        return None
