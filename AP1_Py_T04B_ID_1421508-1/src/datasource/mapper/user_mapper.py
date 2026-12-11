"""Преобразование пользователя между domain и datasource."""

from datasource.model.user_entity import UserEntity
from domain.model.user import User


class DatasourceUserMapper:
    @staticmethod
    def to_entity(user: User) -> UserEntity:
        return UserEntity(
            user_id=user.user_id,
            login=user.login,
            password_hash=user.password_hash,
        )

    @staticmethod
    def to_domain(entity: UserEntity) -> User:
        return User(
            user_id=entity.user_id,
            login=entity.login,
            password_hash=entity.password_hash,
        )
