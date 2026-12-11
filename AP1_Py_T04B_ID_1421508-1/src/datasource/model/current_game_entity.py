"""SQLAlchemy-сущность текущей игры."""

from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, JSON, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from datasource.model.database import Base


class CurrentGameEntity(Base):
    """Персистентная игра; ``Mapped`` отмечает сохраняемые параметры."""

    __tablename__ = "games"

    game_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    board: Mapped[list[list[int]]] = mapped_column(JSON, nullable=False)
    player_x_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )
    player_o_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )
    computer_game: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    state: Mapped[str] = mapped_column(String(32), nullable=False)
    turn_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )
    winner_user_id: Mapped[UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.user_id"), nullable=True
    )

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
