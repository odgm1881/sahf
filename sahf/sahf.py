import asyncio
import socket
import json

from typing import Any

from sahf.general import Request, ResponseHTTP, Response
from sahf.routing import Router, KeyRoute, Routers


class SAHFApi:
    def __init__(
        self, routes: list[Router], host: str = "127.0.0.1", port: int = 8080
    ) -> None:
        self.host: str = host
        self.port: int = port
        self.server_socket = None

        self.routes: Routers = Routers(routes)
        self._tasks = set()

    async def create_server(self):
        self._loop = asyncio.get_running_loop()

        server_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.setblocking(False)

        server_socket.bind((self.host, self.port))
        server_socket.listen()

        self.server_socket = server_socket

        while True:
            try:
                client_sock, addr = await self._loop.sock_accept(server_socket)
            except (OSError, asyncio.CancelledError):
                print("Server cancelled.")
                break

            client_sock.setblocking(False)

            task = asyncio.create_task(self.handler_client(client_sock))
            task.add_done_callback(self._tasks.discard)

            self._tasks.add(task)

    async def handler_client(self, client_sock: socket.socket):
        buf = b""

        try:
            while True:
                try:
                    headers_text, body, buf = await self.read_data(client_sock, buf)
                except (socket.error, ConnectionError):
                    break

                req_obj = Request(*self.request_parse(headers_text, body))
                key_route = KeyRoute(req_obj.base_url, req_obj.method)

                if key_route in self.routes:
                    route = self.routes[key_route]

                    try:
                        response: Response = await route.endpoint(req_obj)
                        http_response = ResponseHTTP.ok(
                            response.data, response.content_type
                        )
                    except Exception as err:
                        http_response = ResponseHTTP.error_500(err)

                    await self.send_data(client_sock, http_response)
                else:
                    await self.send_data(client_sock, ResponseHTTP.not_found())
        finally:
            client_sock.close()

    def request_parse(
        self, headers_text: str, body: str
    ) -> tuple[str, str, dict, Any]:
        headers_text = headers_text.split("\r\n")

        base_data = headers_text[0].split()

        try:
            body = json.loads(body)
        except Exception as _:
            body = body

        method_name, url = base_data[:2]

        try:
            base_url, params = url.split("?")
            params = params.split("&")
            query = {}

            for param in params:
                key, value = param.split("=", 1)
                query[key] = value
        except ValueError as _:
            base_url, query = url, {}

        return method_name, base_url, query, body

    async def read_data(
        self, client_sock: socket.socket, buf: bytes
    ) -> tuple[str, str, bytes]:
        data = buf

        while b"\r\n\r\n" not in data:
            chunk = await self._loop.sock_recv(client_sock, 4096)
            if not chunk:
                raise ConnectionError("Client disconnected")
            data += chunk

        headers, _, rest = data.partition(b"\r\n\r\n")
        headers_text = headers.decode()

        content_length = 0
        for line in headers_text.split("\r\n"):
            if line.lower().startswith("content-length"):
                content_length = int(line.split(":")[1].strip())

        body = rest
        while len(body) < content_length:
            chunk = await self._loop.sock_recv(client_sock, 4096)
            if not chunk:
                raise ConnectionError("Client disconnected")
            body += chunk

        return headers_text, body[:content_length].decode(), body[content_length:]

    async def send_data(self, client_sock: socket.socket, data: bytes):
        await self._loop.sock_sendall(client_sock, data)

    async def __aenter__(self):
        server_task = asyncio.create_task(self.create_server())
        server_task.add_done_callback(self._tasks.discard)

        self._tasks.add(server_task)

        self._serv_task = server_task

        return self._serv_task

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.server_socket:
            self.server_socket.close()

        self._serv_task.cancel()
