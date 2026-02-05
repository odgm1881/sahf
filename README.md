# SAHF — Simple Async HTTP Framework

Лёгкий асинхронный HTTP-фреймворк на Python, построенный на голых сокетах без внешних зависимостей.

## Требования

- Python 3.9+

## Запуск

```bash
python main.py
```

Сервер поднимается на `http://127.0.0.1:8080`.

## Использование

Маршруты регистрируются через `Router`, обработчики — async-функции, принимающие `Request` и возвращающие `Response`:

```python
from sahf.sahf import SAHFApi
from sahf.routing import Router
from sahf.general import Request, Response

users = {
    "1": {"name": "John", "age": 30},
    "2": {"name": "Jane", "age": 25},
}

async def get_users(request: Request):
    return Response(users)

async def put_user(request: Request):
    user_id = request.query.get("id")
    if user_id is None:
        return Response("Missing query param: id")
    users[user_id] = request.body
    return Response({"updated": user_id, "data": users[user_id]})

routes = [
    Router("/users", method="GET", endpoint=get_users),
    Router("/users", method="PUT", endpoint=put_user),
]

async def main():
    async with SAHFApi(routes) as server_task:
        await server_task

import asyncio
asyncio.run(main())
```

## Поддерживаемые методы

GET, POST, PUT, DELETE — любой HTTP-метод работает без дополнительной настройки.

## Request

| Поле | Тип | Описание |
|------|-----|----------|
| `method` | `str` | HTTP-метод (`GET`, `POST`, ...) |
| `base_url` | `str` | URL без query-параметров |
| `query` | `dict` | Query-параметры (`?id=1` -> `{"id": "1"}`) |
| `body` | `Any` | Тело запроса (автоматически парсится из JSON) |

## Response

Принимает любые данные. `dict` и `list` автоматически сериализуются в JSON, остальное — plain text:

```python
Response({"key": "value"})  # application/json
Response("plain text")      # text/plain
```

## Пример тестирования через curl

Получить все пользователи:
```bash
curl http://localhost:8080/users
```

Обновить пользователя:
```bash
curl -X PUT "http://localhost:8080/users?id=1" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Updated", "age": 31}'
```
