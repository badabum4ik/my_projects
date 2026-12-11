"""Веб-представление игрового поля."""

from dataclasses import dataclass


@dataclass(slots=True)
class GameFieldDto:
    """Изменяемая матрица для JSON, принимаемая от клиентов и возвращаемая им."""

    cells: list[list[int]]
