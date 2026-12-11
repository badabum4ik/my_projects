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
    )
    # Хранение графа в extensions позволяет проверять его без глобальных переменных.
    app.extensions["container"] = actual_container
    return app
