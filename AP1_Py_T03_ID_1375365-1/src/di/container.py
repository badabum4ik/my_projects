"""Контейнер для ручного внедрения зависимостей."""

from datasource.mapper.game_mapper import DatasourceGameMapper
from datasource.repository.game_storage import GameStorage
from datasource.repository.in_memory_game_repository import InMemoryGameRepository
from datasource.service.game_service_impl import GameServiceImpl
from web.mapper.game_mapper import WebGameMapper


class Container:
    """Создать и хранить полный граф объектов приложения."""

    def __init__(self) -> None:
        # Для каждого контейнера приложения создаётся ровно одно хранилище (одиночка).
        self.game_storage = GameStorage()
        self.datasource_mapper = DatasourceGameMapper()
        self.game_repository = InMemoryGameRepository(
            storage=self.game_storage,
            mapper=self.datasource_mapper,
        )
        self.game_service = GameServiceImpl(repository=self.game_repository)
        self.web_mapper = WebGameMapper()
