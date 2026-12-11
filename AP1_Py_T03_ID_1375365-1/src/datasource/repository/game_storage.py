"""Потокобезопасная коллекция для хранения текущих игр."""

from threading import RLock

from datasource.model.current_game_entity import CurrentGameEntity


class GameStorage:
    """Словарь, каждый доступ к которому защищён реентерабельной блокировкой."""

    def __init__(self) -> None:
        self._games: dict[str, CurrentGameEntity] = {}
        self._lock = RLock()

    def put(self, entity: CurrentGameEntity) -> None:
        """Потокобезопасно добавить или заменить сущность."""
        with self._lock:
            self._games[entity.game_id] = entity

    def get(self, game_id: str) -> CurrentGameEntity | None:
        """Вернуть сущность по идентификатору или None, если она не сохранялась."""
        with self._lock:
            return self._games.get(game_id)

    def count(self) -> int:
        """Вернуть количество одновременно хранящихся игр."""
        with self._lock:
            return len(self._games)
