"""Реализация репозитория игр в памяти."""

from uuid import UUID

from datasource.mapper.game_mapper import DatasourceGameMapper
from datasource.repository.game_repository import GameRepository
from datasource.repository.game_storage import GameStorage
from domain.model.current_game import CurrentGame


class InMemoryGameRepository(GameRepository):
    """Преобразовывать доменные модели и делегировать хранение GameStorage."""

    def __init__(self, storage: GameStorage, mapper: DatasourceGameMapper) -> None:
        self._storage = storage
        self._mapper = mapper

    def save(self, game: CurrentGame) -> None:
        entity = self._mapper.to_entity(game)
        self._storage.put(entity)

    def get(self, game_id: UUID) -> CurrentGame | None:
        entity = self._storage.get(str(game_id))
        if entity is None:
            return None
        return self._mapper.to_domain(entity)
