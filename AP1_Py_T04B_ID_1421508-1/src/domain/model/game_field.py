"""Доменная модель поля для игры в крестики-нолики."""

from __future__ import annotations

from dataclasses import dataclass


BOARD_SIZE = 3
EMPTY = 0
PLAYER = 1
COMPUTER = 2
ALLOWED_CELL_VALUES = frozenset({EMPTY, PLAYER, COMPUTER})  # неизменяемое множество


@dataclass(frozen=True, slots=True)
class GameField:
    """Неизменяемая матрица целых чисел размером 3x3

    0 — пустая клетка, 1 — первый игрок (X), 2 — второй игрок или компьютер (O)
    """

    cells: tuple[tuple[int, ...], ...]  # кортежи делают поле неизменяемым

    def __post_init__(self) -> None:
        """Отклонить некорректную матрицу сразу после создания объекта"""
        if len(self.cells) != BOARD_SIZE:
            raise ValueError("Игровое поле должно содержать ровно 3 строки")

        for row in self.cells:
            if len(row) != BOARD_SIZE:
                raise ValueError("Каждая строка игрового поля должна содержать ровно 3 клетки")
            for cell in row:
                # в python bool является подклассом int, поэтому его нужно исключить явно
                if isinstance(cell, bool) or not isinstance(cell, int):
                    raise ValueError("Значения клеток должны быть целыми числами")
                if cell not in ALLOWED_CELL_VALUES:
                    raise ValueError("Клетка может содержать только 0, 1 или 2")

    @classmethod
    def empty(cls) -> GameField:
        """Создать новое пустое поле размером 3x3"""
        return cls(tuple(tuple(EMPTY for _ in range(BOARD_SIZE)) for _ in range(BOARD_SIZE)))

    @classmethod
    def from_rows(cls, rows: list[list[int]] | tuple[tuple[int, ...], ...]) -> GameField:
        """Скопировать матрицеподобное значение в неизменяемое доменное представление"""
        try:
            cells = tuple(tuple(row) for row in rows)
        except TypeError as error:
            raise ValueError("Игровое поле должно быть матрицей 3x3") from error
        return cls(cells)

    def with_move(self, row: int, column: int, mark: int) -> GameField:
        """Вернуть новое поле, поместив ``mark`` в одну пустую клетку"""
        if not (0 <= row < BOARD_SIZE and 0 <= column < BOARD_SIZE):
            raise ValueError("Координаты хода находятся за пределами поля")
        if mark not in (PLAYER, COMPUTER):
            raise ValueError("Ход можно сделать только значением 1 или 2")
        if self.cells[row][column] != EMPTY:
            raise ValueError("Нельзя сделать ход в занятую клетку")

        mutable_rows = [list(current_row) for current_row in self.cells]
        mutable_rows[row][column] = mark
        return GameField.from_rows(mutable_rows)

    def count(self, value: int) -> int:
        """Подсчитать клетки со значением ``value``"""
        return sum(row.count(value) for row in self.cells)

    def is_full(self) -> bool:
        """Вернуть True, если пустых клеток не осталось"""
        return all(cell != EMPTY for row in self.cells for cell in row)

    def to_rows(self) -> list[list[int]]:
        """Вернуть защитную копию матрицы в формате, совместимом с JSON"""
        return [list(row) for row in self.cells]
