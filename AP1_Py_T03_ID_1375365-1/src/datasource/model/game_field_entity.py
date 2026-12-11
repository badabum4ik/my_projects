"""Представление игрового поля в источнике данных."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GameFieldEntity:
    """Неизменяемая матрица, хранящаяся в источнике данных в памяти."""

    cells: tuple[tuple[int, ...], ...]
