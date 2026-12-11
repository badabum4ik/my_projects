"""Доменная реализация правил игры в крестики-нолики."""

from uuid import UUID, uuid4

from domain.model.current_game import CurrentGame, GameState
from domain.model.game_field import BOARD_SIZE, COMPUTER, EMPTY, PLAYER, GameField
from domain.repository.game_repository import GameRepository
from domain.service.game_service import GameService


MOVE_PRIORITY = ((1, 1), (0, 0), (0, 2), (2, 0), (2, 2), (0, 1), (1, 0), (1, 2), (2, 1))


class GameServiceImpl(GameService):
    """Реализовать игровые сценарии, не завися от способа хранения."""

    def __init__(self, repository: GameRepository) -> None:
        self._repository = repository

    def create_game(self, user_id: UUID, computer_game: bool) -> CurrentGame:
        game = CurrentGame(
            game_id=uuid4(),
            field=GameField.empty(),
            player_x_id=user_id,
            computer_game=computer_game,
            state=GameState.PLAYER_TURN if computer_game else GameState.WAITING_FOR_PLAYERS,
            turn_user_id=user_id if computer_game else None,
        )
        self._repository.save(game)
        return game

    def get_game(self, game_id: UUID) -> CurrentGame | None:
        return self._repository.get(game_id)

    def list_available_games(self) -> list[CurrentGame]:
        return self._repository.list_waiting()

    def join_game(self, game_id: UUID, user_id: UUID) -> CurrentGame:
        def join(game: CurrentGame) -> CurrentGame:
            if game.computer_game or game.state != GameState.WAITING_FOR_PLAYERS:
                raise ValueError("Игра недоступна для присоединения")
            if game.player_x_id == user_id:
                raise ValueError("Создатель игры не может присоединиться повторно")
            return CurrentGame(
                game_id=game.game_id,
                field=game.field,
                player_x_id=game.player_x_id,
                player_o_id=user_id,
                computer_game=False,
                state=GameState.PLAYER_TURN,
                turn_user_id=game.player_x_id,
            )

        result = self._repository.update(game_id, join)
        if result is None:
            raise LookupError("Игра не найдена")
        return result

    def make_move(self, game_id: UUID, user_id: UUID, field: GameField) -> CurrentGame:
        if not isinstance(field, GameField):
            raise ValueError("Игровое поле имеет неверный формат")

        def move(game: CurrentGame) -> CurrentGame:
            if game.state != GameState.PLAYER_TURN:
                raise ValueError("Сейчас в этой игре нельзя сделать ход")
            if game.turn_user_id != user_id:
                raise ValueError("Сейчас ход другого игрока")
            self._validate_single_move(game.field, field, game.mark_for(user_id))
            updated = self._with_state(game, field, self._other_player(game, user_id))
            if game.computer_game and updated.state == GameState.PLAYER_TURN:
                updated = self._with_state(
                    updated,
                    self._best_computer_move(updated.field),
                    game.player_x_id,
                )
            return updated

        result = self._repository.update(game_id, move)
        if result is None:
            raise LookupError("Игра не найдена")
        return result

    def process_player_turn(self, game: CurrentGame) -> CurrentGame:
        """Поддержать сценарий T03: ход X, затем автоматический ход O."""

        def process(previous: CurrentGame) -> CurrentGame:
            if self.is_game_over(previous):
                raise ValueError("Игра уже завершена; новые ходы запрещены")
            self._validate_single_move(previous.field, game.field, PLAYER)
            interim = self._with_state(previous, game.field, None)
            if self.is_game_over(interim):
                return interim
            return self._with_state(
                interim,
                self._best_computer_move(interim.field),
                previous.player_x_id,
            )

        result = self._repository.update(game.game_id, process)
        if result is not None:
            return result

        initial = CurrentGame(
            game_id=game.game_id,
            field=GameField.empty(),
            player_x_id=game.player_x_id,
            computer_game=True,
            state=GameState.PLAYER_TURN,
            turn_user_id=game.player_x_id,
        )
        result = process(initial)
        self._repository.save(result)
        return result

    def validate_game(self, game: CurrentGame) -> None:
        previous = self._repository.get(game.game_id)
        if previous is not None and self.is_game_over(previous):
            raise ValueError("Игра уже завершена; новые ходы запрещены")
        old_field = previous.field if previous is not None else GameField.empty()
        self._validate_single_move(old_field, game.field, PLAYER)

    def get_next_move(self, game: CurrentGame) -> CurrentGame:
        next_field = self._best_computer_move(game.field)
        return self._with_state(game, next_field, game.player_x_id)

    def is_game_over(self, game: CurrentGame) -> bool:
        return self._winner(game.field) is not None or game.field.is_full()

    @staticmethod
    def _other_player(game: CurrentGame, user_id: UUID) -> UUID | None:
        return game.player_o_id if user_id == game.player_x_id else game.player_x_id

    @staticmethod
    def _validate_single_move(old: GameField, new: GameField, mark: int) -> None:
        # сравнение полей не позволяет изменить или удалить предыдущие ходы
        changes = [
            (row, column, old.cells[row][column], new.cells[row][column])
            for row in range(BOARD_SIZE)
            for column in range(BOARD_SIZE)
            if old.cells[row][column] != new.cells[row][column]
        ]
        if len(changes) != 1:
            raise ValueError("За запрос нужно изменить ровно одну клетку")
        row, column, old_value, new_value = changes[0]
        if old_value != EMPTY:
            raise ValueError(f"Клетка ({row}, {column}) уже занята")
        if new_value != mark:
            raise ValueError(f"Игрок должен ходить знаком {mark}")

    def _with_state(self, game: CurrentGame, field: GameField, next_user: UUID | None) -> CurrentGame:
        winner_mark = self._winner(field)
        winner_id = game.player_x_id if winner_mark == PLAYER else (
            game.player_o_id if winner_mark == COMPUTER and not game.computer_game else None
        )
        if winner_mark == COMPUTER and game.computer_game:
            state = GameState.COMPUTER_WON
        elif winner_mark is not None:
            state = GameState.PLAYER_WON
        elif field.is_full():
            state = GameState.DRAW
        else:
            state = GameState.PLAYER_TURN
        return CurrentGame(
            game_id=game.game_id,
            field=field,
            player_x_id=game.player_x_id,
            player_o_id=game.player_o_id,
            computer_game=game.computer_game,
            state=state,
            turn_user_id=next_user if state == GameState.PLAYER_TURN else None,
            winner_user_id=winner_id,
        )

    def _best_computer_move(self, field: GameField) -> GameField:
        if self._winner(field) is not None or field.is_full():
            return field
        best_score, best_move = -10_000, None
        for row, column in MOVE_PRIORITY:
            if field.cells[row][column] == EMPTY:
                score = self._minimax(field.with_move(row, column, COMPUTER), False, 1)
                if score > best_score:
                    best_score, best_move = score, (row, column)
        return field if best_move is None else field.with_move(*best_move, COMPUTER)

    def _minimax(self, field: GameField, maximizing: bool, depth: int) -> int:
        winner = self._winner(field)
        if winner == COMPUTER:
            return 10 - depth
        if winner == PLAYER:
            return depth - 10
        if field.is_full():
            return 0
        scores = [
            # компьютер максимизирует оценку, пользователь минимизирует
            self._minimax(
                field.with_move(row, column, COMPUTER if maximizing else PLAYER),
                not maximizing,
                depth + 1,
            )
            for row, column in MOVE_PRIORITY
            if field.cells[row][column] == EMPTY
        ]
        return max(scores) if maximizing else min(scores)

    @staticmethod
    def _winning_lines(field: GameField) -> tuple[tuple[int, int, int], ...]:
        cells = field.cells
        columns = tuple(
            tuple(cells[row][column] for row in range(BOARD_SIZE))
            for column in range(BOARD_SIZE)
        )
        diagonals = (
            tuple(cells[index][index] for index in range(BOARD_SIZE)),
            tuple(cells[index][BOARD_SIZE - index - 1] for index in range(BOARD_SIZE)),
        )
        return cells + columns + diagonals

    @classmethod
    def _winner(cls, field: GameField) -> int | None:
        return next(
            (
                line[0]
                for line in cls._winning_lines(field)
                if line[0] != EMPTY and line[0] == line[1] == line[2]
            ),
            None,
        )
