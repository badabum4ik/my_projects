"""HTTP-контроллеры (blueprint-модули Flask)."""

from web.route.auth_route import create_auth_blueprint
from web.route.game_route import create_game_blueprint
from web.route.user_route import create_user_blueprint

__all__ = ["create_auth_blueprint", "create_game_blueprint", "create_user_blueprint"]
