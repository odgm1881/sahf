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