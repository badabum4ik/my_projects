"""Репозиторий игр на SQLAlchemy."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from datasource.mapper.game_mapper import DatasourceGameMapper
from datasource.model.current_game_entity import CurrentGameEntity
from domain.model.current_game import CurrentGame, GameState
from domain.repository.game_repository import GameRepository, GameUpdater


class SqlAlchemyGameRepository(GameRepository):
    def __init__(self, sessions: sessionmaker[Session], mapper: DatasourceGameMapper) -> None:
        self._sessions = sessions
        self._mapper = mapper

    def save(self, game: CurrentGame) -> None:
        with self._sessions.begin() as session:
            session.merge(self._mapper.to_entity(game))

    def get(self, game_id: UUID) -> CurrentGame | None:
        with self._sessions() as session:
            entity = session.get(CurrentGameEntity, game_id)
            return None if entity is None else self._mapper.to_domain(entity)

    def list_waiting(self) -> list[CurrentGame]:
        with self._sessions() as session:
            entities = session.scalars(
                select(CurrentGameEntity)
                .where(CurrentGameEntity.state == GameState.WAITING_FOR_PLAYERS.value)
                .order_by(CurrentGameEntity.game_id)
            ).all()
            return [self._mapper.to_domain(entity) for entity in entities]

    def update(self, game_id: UUID, updater: GameUpdater) -> CurrentGame | None:
        """Обновить игру под блокировкой строки PostgreSQL."""
        with self._sessions.begin() as session:
            # блокировка строки предотвращает одновременное изменение одной игры
            entity = session.scalar(
                select(CurrentGameEntity)
                .where(CurrentGameEntity.game_id == game_id)
                .with_for_update()
            )
            if entity is None:
                return None
            updated = updater(self._mapper.to_domain(entity))
            mapped = self._mapper.to_entity(updated)
            entity.board = mapped.board
            entity.player_x_id = mapped.player_x_id
            entity.player_o_id = mapped.player_o_id
            entity.computer_game = mapped.computer_game
            entity.state = mapped.state
            entity.turn_user_id = mapped.turn_user_id
            entity.winner_user_id = mapped.winner_user_id
            return updated
