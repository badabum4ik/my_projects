"""Endpoint публичной информации о пользователе."""

from uuid import UUID
from flask import Blueprint, jsonify
from domain.service.user_service import UserService
from web.mapper.user_mapper import WebUserMapper
from web.model.error_response import ErrorResponse


def create_user_blueprint(service: UserService, mapper: WebUserMapper) -> Blueprint:
    blueprint = Blueprint("users", __name__)

    @blueprint.get("/users/<uuid:user_id>")
    def get_user(user_id: UUID):
        user = service.get(user_id)
        if user is None:
            return jsonify(ErrorResponse("USER_NOT_FOUND", "Пользователь не найден").to_dict()), 404
        return jsonify(mapper.to_dict(mapper.to_dto(user))), 200

    return blueprint
