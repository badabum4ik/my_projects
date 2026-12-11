"""Endpoint-ы регистрации и авторизации."""

from flask import Blueprint, jsonify, request

from domain.service.auth_service import AuthService
from web.mapper.user_mapper import WebUserMapper
from web.model.error_response import ErrorResponse
from web.model.sign_up_request_dto import SignUpRequestDto


def create_auth_blueprint(service: AuthService, mapper: WebUserMapper) -> Blueprint:
    blueprint = Blueprint("auth", __name__)

    @blueprint.post("/auth/signup")
    def sign_up():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(ErrorResponse("INVALID_JSON", "Ожидается JSON-объект").to_dict()), 400
        try:
            dto = SignUpRequestDto(payload.get("login"), payload.get("password"))
            success = service.register(mapper.sign_up_to_domain(dto))
        except ValueError as error:
            return jsonify(ErrorResponse("INVALID_CREDENTIALS", str(error)).to_dict()), 400
        if not success:
            return jsonify({"success": False, "error": {"code": "LOGIN_EXISTS",
                            "message": "Такой логин уже зарегистрирован"}}), 409
        return jsonify({"success": True}), 201

    @blueprint.route("/auth/login", methods=["GET", "POST"])
    def authorize():
        user_id = service.authorize(request.headers.get("Authorization"))
        if user_id is None:
            response = jsonify(ErrorResponse("UNAUTHORIZED", "Неверный логин или пароль").to_dict())
            response.headers["WWW-Authenticate"] = 'Basic realm="tic-tac-toe"'
            return response, 401
        return jsonify({"user_id": str(user_id)}), 200

    return blueprint
