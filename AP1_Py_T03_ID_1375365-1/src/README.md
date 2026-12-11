## Запуск

### Подготовка и проверка проекта

В первом терминале:

```bash
cd AP1_Py_T03_ID_1375365-1/src
```

```bash
python3 -m venv .venv
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

На macOS порт `5000` часто занят функцией AirPlay Receiver (`ControlCenter`)

```bash
python -m flask --app app:create_app run --debug --port 5001
```

### Отправка первого хода

На втором терминале

```bash
curl -i -X POST \
  "http://127.0.0.1:5001/game/9fc649c7-7029-4bbf-9d54-734def4a9ec2?format=curl" \
  -H "Content-Type: application/json" \
  -d '{
    "id": "9fc649c7-7029-4bbf-9d54-734def4a9ec2",
    "board": [
      [1, 0, 0],
      [0, 0, 0],
      [0, 0, 0]
    ]
  }'
```

Новая игра:

```bash
NEW_GAME_ID=$(python -c 'from uuid import uuid4; print(uuid4())')

curl -i -X POST \
  "http://127.0.0.1:5001/game/$NEW_GAME_ID?format=curl" \
  -H "Content-Type: application/json" \
  -d "{
    \"id\": \"$NEW_GAME_ID\",
    \"board\": [
      [1, 0, 0],
      [0, 0, 0],
      [0, 0, 0]
    ]
  }"
```
