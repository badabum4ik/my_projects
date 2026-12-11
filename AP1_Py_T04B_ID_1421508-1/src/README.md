# Крестики-нолики — T04

Flask API с HTTP Basic-аутентификацией, партиями пользователь–пользователь и
пользователь–компьютер. Пользователи и текущие игры хранятся в PostgreSQL через
SQLAlchemy 2. Пароли сохраняются как `scrypt`-хеши Werkzeug, а не открытым текстом.
Для запуска требуется Python 3.11 или новее.

## Запуск

Для запуска HTTP API:

```bash
python3 main.py
```

По умолчанию API откроется на `http://127.0.0.1:5001`. Другой порт задаётся через
переменную окружения, например `PORT=8080 python3 main.py`.

### Подготовка окружения

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Подними PostgreSQL любым удобным способом. Для установленного через Homebrew:

```bash
brew services start postgresql@18
psql postgres -c "CREATE ROLE tictactoe WITH LOGIN PASSWORD 'tictactoe';"
createdb -O tictactoe tictactoe
```

Команды создания роли и базы выполняются только один раз. Если они уже существуют,
повторять их не нужно.

Стандартное подключение уже задано в приложении:

```text
postgresql+psycopg://tictactoe:tictactoe@localhost:5432/tictactoe
```

Поэтому после подготовки PostgreSQL достаточно выполнить `python3 main.py`.
Для другого сервера установи переменную:

```bash
export DATABASE_URL='postgresql+psycopg://user:password@host:5432/database'
```

При запуске SQLAlchemy создаёт отсутствующие таблицы `users` и `games`. SQLite
не используется обычным приложением и создаётся явно только методом
`Container.for_testing()` в автотестах.

## API

Только регистрация и проверка логина доступны без авторизации:

- `POST /auth/signup` — JSON `{"login":"alice","password":"secret1"}`;
- `GET|POST /auth/login` — возвращает UUID пользователя;
- `POST /games` — создать игру, JSON `{"opponent":"computer"}` или `{"opponent":"user"}`;
- `GET /games` — список партий, ожидающих второго игрока;
- `POST /games/<game_uuid>/join` — присоединиться;
- `POST /game/<game_uuid>` — обновить игру: ход как `{"row":0,"column":1}` либо полное поле в `board`;
- `GET /games/<game_uuid>` — получить игру;
- `GET /users/<user_uuid>` — получить UUID и логин пользователя.

Во всех защищённых запросах нужен заголовок `Authorization`. Поддерживаются обе
формы заголовка: `Basic base64(login:password)` и просто `base64(login:password)`.

```bash
TOKEN=$(printf 'alice:secret1' | base64)
curl -H "Authorization: Basic $TOKEN" http://127.0.0.1:5001/games
```

Ответ игры содержит поле, состояние (`waiting_for_players`, `player_turn`,
`draw`, `player_won`, `computer_won`), UUID текущего хода/победителя и
  соответствие игроков знакам X/O. Адрес `/game/...` из T03 сохранён для
  совместимости.

## Игра двух пользователей

Сначала запусти API в первом терминале:

```bash
cd /путь/к/проекту/src
source .venv/bin/activate
python3 main.py
```

Все следующие команды выполняй во втором терминале из той же директории.

### 1. Зарегистрировать Alice и Bob

```bash
curl -s -X POST http://127.0.0.1:5001/auth/signup \
  -H 'Content-Type: application/json' \
  -d '{"login":"alice","password":"secret1"}'

curl -s -X POST http://127.0.0.1:5001/auth/signup \
  -H 'Content-Type: application/json' \
  -d '{"login":"bobby","password":"secret2"}'
```

Если пользователь уже существует, сервер вернёт `LOGIN_EXISTS`; можно продолжать
с существующим паролем.

### 2. Подготовить Basic Auth

```bash
ALICE_TOKEN=$(printf 'alice:secret1' | base64)
BOB_TOKEN=$(printf 'bobby:secret2' | base64)
```

### 3. Alice создаёт игру с пользователем

```bash
GAME_ID=$(
  curl -s -X POST http://127.0.0.1:5001/games \
    -H "Authorization: Basic $ALICE_TOKEN" \
    -H 'Content-Type: application/json' \
    -d '{"opponent":"user"}' \
  | python -c 'import json, sys; print(json.load(sys.stdin)["id"])'
)

echo "$GAME_ID"
```

До присоединения Bob состояние равно `waiting_for_players`.

### 4. Bob смотрит доступные игры и присоединяется

```bash
curl -s http://127.0.0.1:5001/games \
  -H "Authorization: Basic $BOB_TOKEN"

curl -s -X POST "http://127.0.0.1:5001/games/$GAME_ID/join" \
  -H "Authorization: Basic $BOB_TOKEN"
```

Alice получает знак X и первый ход, Bob — знак O.

### 5. Игроки ходят по очереди

Ход Alice в левый верхний угол:

```bash
curl -s -X POST "http://127.0.0.1:5001/game/$GAME_ID" \
  -H "Authorization: Basic $ALICE_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"row":0,"column":0}'
```

Ход Bob в центр:

```bash
curl -s -X POST "http://127.0.0.1:5001/game/$GAME_ID" \
  -H "Authorization: Basic $BOB_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"row":1,"column":1}'
```

Координаты `row` и `column` принимают значения от `0` до `2`. Поле
`turn_user_id` в ответе показывает UUID пользователя, который должен ходить
следующим. Текущее состояние можно получить в любой момент:

```bash
curl -s "http://127.0.0.1:5001/games/$GAME_ID" \
  -H "Authorization: Basic $ALICE_TOKEN"
```
