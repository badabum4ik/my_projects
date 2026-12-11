"""SQLAlchemy-реализация репозитория пользователей."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from datasource.mapper.user_mapper import DatasourceUserMapper
from datasource.model.user_entity import UserEntity
from domain.model.user import User
from domain.repository.user_repository import UserRepository


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, sessions: sessionmaker[Session], mapper: DatasourceUserMapper) -> None:
        self._sessions = sessions
        self._mapper = mapper

    def add(self, user: User) -> bool:
        try:
            with self._sessions.begin() as session:
                session.add(self._mapper.to_entity(user))
            return True
        except IntegrityError:
            return False

    def get(self, user_id: UUID) -> User | None:
        with self._sessions() as session:
            entity = session.get(UserEntity, user_id)
            return None if entity is None else self._mapper.to_domain(entity)

    def get_by_login(self, login: str) -> User | None:
        with self._sessions() as session:
            entity = session.scalar(select(UserEntity).where(UserEntity.login == login))
            return None if entity is None else self._mapper.to_domain(entity)
