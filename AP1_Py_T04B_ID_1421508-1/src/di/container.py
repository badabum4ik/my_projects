"""Сборка зависимостей приложения и подключение SQLAlchemy."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datasource.mapper.game_mapper import DatasourceGameMapper
from datasource.mapper.user_mapper import DatasourceUserMapper
from datasource.model import Base, CurrentGameEntity, UserEntity
from datasource.repository.sqlalchemy_game_repository import SqlAlchemyGameRepository
from datasource.repository.sqlalchemy_user_repository import SqlAlchemyUserRepository
from domain.service.auth_service import AuthService
from domain.service.game_service_impl import GameServiceImpl
from domain.service.user_service import UserService
from web.mapper.game_mapper import WebGameMapper
from web.mapper.user_mapper import WebUserMapper


DEFAULT_POSTGRESQL_URL = (
    "postgresql+psycopg://tictactoe:tictactoe@localhost:5432/tictactoe"
)
TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"


class Container:
    """Создать SQLAlchemy engine, репозитории и прикладные сервисы."""

    def __init__(self, database_url: str | None = None, *, testing: bool = False) -> None:
        if testing:
            self.database_url = database_url or TEST_DATABASE_URL
        else:
            self.database_url = database_url or os.getenv("DATABASE_URL", DEFAULT_POSTGRESQL_URL)
        options: dict[str, object] = {"pool_pre_ping": True}
        if self.database_url == TEST_DATABASE_URL:
            # staticpool сохраняет одну in-memory базу для всех тестовых сессий
            options.update(connect_args={"check_same_thread": False}, poolclass=StaticPool)
        self.engine = create_engine(self.database_url, **options)
        self.sessions = sessionmaker(self.engine, expire_on_commit=False)
        Base.metadata.create_all(self.engine)

        # контейнер создаёт единый граф зависимостей без глобальных экземпляров
        self.datasource_mapper = DatasourceGameMapper()
        self.datasource_user_mapper = DatasourceUserMapper()
        self.user_repository = SqlAlchemyUserRepository(self.sessions, self.datasource_user_mapper)
        self.game_repository = SqlAlchemyGameRepository(self.sessions, self.datasource_mapper)
        self.user_service = UserService(self.user_repository)
        self.auth_service = AuthService(self.user_service)
        self.game_service = GameServiceImpl(self.game_repository)
        self.web_mapper = WebGameMapper()
        self.web_user_mapper = WebUserMapper()

    @classmethod
    def for_testing(cls) -> "Container":
        """Создать изолированный контейнер с SQLite только для автотестов."""
        return cls(testing=True)
