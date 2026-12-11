"""Фабрика приложения Flask."""

from flask import Flask

from di.container import Container
from web.module.game_module import register_game_module


def create_app(container: Container | None = None) -> Flask:
    """Создать изолированное приложение Flask"""
    actual_container = container if container is not None else Container()
    app = Flask(__name__)
    app.json.ensure_ascii = False
    register_game_module(
        app=app,
        service=actual_container.game_service,
        mapper=actual_container.web_mapper,
        auth_service=actual_container.auth_service,
        user_service=actual_container.user_service,
        user_mapper=actual_container.web_user_mapper,
    )
    app.config["DATABASE_URL"] = actual_container.database_url
    # хранение графа в extensions позволяет проверять его без глобальных переменных
    app.extensions["container"] = actual_container
    return app
