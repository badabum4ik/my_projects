"""Модель игрового поля в представлении источника данных."""

from dataclasses import dataclass


@dataclass(slots=True)
class GameFieldEntity:
    """JSON-совместимое представление матрицы, хранимой вместе с игрой."""

    cells: list[list[int]]
