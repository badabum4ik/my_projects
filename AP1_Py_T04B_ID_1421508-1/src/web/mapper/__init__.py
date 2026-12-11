"""Мапперы между веб-моделями и доменными моделями."""

from web.mapper.game_mapper import WebGameMapper
from web.mapper.user_mapper import WebUserMapper

__all__ = ["WebGameMapper", "WebUserMapper"]
