"""Реализация контракта доменного сервиса на основе репозитория."""

from __future__ import annotations

from threading import RLock

from datasource.repository.game_repository import GameRepository
from domain.model.current_game import CurrentGame
from domain.model.game_field import BOARD_SIZE, COMPUTER, EMPTY, PLAYER, GameField
from domain.service.game_service import GameService


# Равноценные позиции минимакса проверяются в этом порядке, чтобы игра выглядела естественно.
MOVE_PRIORITY = (
    (1, 1),
    (0, 0),
    (0, 2),
    (2, 0),
    (2, 2),
    (0, 1),
    (1, 0),
    (1, 2),
    (2, 1),
)


class GameServiceImpl(GameService):
    """Проверять ходы, запускать минимакс и сохранять независимые игры."""

    def __init__(self, repository: GameRepository) -> None:
        self._repository = repository
        # Одна блокировка объединяет чтение, проверку, вычисление и запись в единую транзакцию.
        self._turn_lock = RLock()

    def process_player_turn(self, game: CurrentGame) -> CurrentGame:
        """Выполнить один полный запрос без состояния гонки в рамках одной игры."""
        with self._turn_lock:
            self.validate_game(game)

            if self.is_game_over(game):
                result = game
            else:
                result = self.get_next_move(game)

            self._repository.save(result)
            return result

    def validate_game(self, game: CurrentGame) -> None:
        """Проверить историю, число ходов, их порядок и невозможные победы."""
        previous = self._repository.get(game.game_id)
        previous_field = previous.field if previous is not None else GameField.empty()

        if previous is not None and self.is_game_over(previous):
            raise ValueError("Игра уже завершена; новые ходы запрещены")

        changed_cells: list[tuple[int, int, int, int]] = []
        for row in range(BOARD_SIZE):
            for column in range(BOARD_SIZE):
                old_value = previous_field.cells[row][column]
                new_value = game.field.cells[row][column]
                if old_value != new_value:
                    changed_cells.append((row, column, old_value, new_value))

        if len(changed_cells) != 1:
            raise ValueError("За один запрос игрок должен изменить ровно одну клетку")

        row, column, old_value, new_value = changed_cells[0]
        if old_value != EMPTY:
            raise ValueError(f"Нельзя изменять предыдущий ход в клетке ({row}, {column})")
        if new_value != PLAYER:
            raise ValueError("Новая клетка игрока должна содержать значение 1")

        player_count = game.field.count(PLAYER)
        computer_count = game.field.count(COMPUTER)
        if player_count != computer_count + 1:
            raise ValueError("Нарушен порядок ходов: после хода игрока единиц должно быть на одну больше")

        if len(self._winners(game.field)) > 1:
            raise ValueError("Некорректное поле: одновременно победили оба участника")

    def get_next_move(self, game: CurrentGame) -> CurrentGame:
        """Выбрать ход компьютера с наивысшей оценкой минимакса."""
        if self.is_game_over(game):
            return game

        best_score = -10_000
        best_move: tuple[int, int] | None = None

        for row, column in MOVE_PRIORITY:
            if game.field.cells[row][column] != EMPTY:
                continue
            candidate = game.field.with_move(row, column, COMPUTER)
            score = self._minimax(candidate, maximizing=False, depth=1)
            if score > best_score:
                best_score = score
                best_move = (row, column)

        if best_move is None:
            return game

        updated_field = game.field.with_move(best_move[0], best_move[1], COMPUTER)
        return CurrentGame(game_id=game.game_id, field=updated_field)

    def is_game_over(self, game: CurrentGame) -> bool:
        """Игра завершается при победной линии или после заполнения всех девяти клеток."""
        return self._winner(game.field) is not None or game.field.is_full()

    def _minimax(self, field: GameField, maximizing: bool, depth: int) -> int:
        """Рекурсивно оценить все возможные продолжения для ``field``."""
        winner = self._winner(field)
        if winner == COMPUTER:
            return 10 - depth
        if winner == PLAYER:
            return depth - 10
        if field.is_full():
            return 0

        if maximizing:
            best_score = -10_000
            for row, column in MOVE_PRIORITY:
                if field.cells[row][column] == EMPTY:
                    candidate = field.with_move(row, column, COMPUTER)
                    score = self._minimax(candidate, maximizing=False, depth=depth + 1)
                    best_score = max(best_score, score)
            return best_score

        best_score = 10_000
        for row, column in MOVE_PRIORITY:
            if field.cells[row][column] == EMPTY:
                candidate = field.with_move(row, column, PLAYER)
                score = self._minimax(candidate, maximizing=True, depth=depth + 1)
                best_score = min(best_score, score)
        return best_score

    @staticmethod
    def _winning_lines(field: GameField) -> tuple[tuple[int, int, int], ...]:
        """Сформировать три строки, три столбца и две диагонали."""
        cells = field.cells
        rows = tuple(tuple(cells[row][column] for column in range(BOARD_SIZE)) for row in range(BOARD_SIZE))
        columns = tuple(tuple(cells[row][column] for row in range(BOARD_SIZE)) for column in range(BOARD_SIZE))
        diagonals = (
            tuple(cells[index][index] for index in range(BOARD_SIZE)),
            tuple(cells[index][BOARD_SIZE - 1 - index] for index in range(BOARD_SIZE)),
        )
        return rows + columns + diagonals

    @classmethod
    def _winners(cls, field: GameField) -> frozenset[int]:
        """Вернуть все метки, образующие победную линию."""
        winners: set[int] = set()
        for line in cls._winning_lines(field):
            if line[0] != EMPTY and line[0] == line[1] == line[2]:
                winners.add(line[0])
        return frozenset(winners)

    @classmethod
    def _winner(cls, field: GameField) -> int | None:
        """Вернуть одну победившую метку или None, если победителя нет."""
        winners = cls._winners(field)
        if COMPUTER in winners:
            return COMPUTER
        if PLAYER in winners:
            return PLAYER
        return None
