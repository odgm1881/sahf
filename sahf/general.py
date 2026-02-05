import json

from typing import Any
from dataclasses import dataclass


@dataclass(repr=False)
class Request:
    method: str
    base_url: str
    query: dict
    body: Any

    def __repr__(self) -> str:
        return str(self.body)


class ResponseHTTP:
    @staticmethod
    def ok(body: bytes, content_type: str = "text/plain") -> bytes:
        return (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: " + content_type.encode() + b"\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n"
            + body
        )

    @staticmethod
    def not_found() -> bytes:
        body = b"Not Found"
        return (
            b"HTTP/1.1 404 Not Found\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n"
            + body
        )

    @staticmethod
    def error_500(err: Exception) -> bytes:
        print(f"[ERROR] {err}")
        body = b"Internal Server Error"

        return (
            b"HTTP/1.1 500 Internal Server Error\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n"
            + body
        )
    

class Response:
    def __init__(self, data: Any) -> None:
        if isinstance(data, (dict, list)):
            self.content_type = "application/json"
            self.data = json.dumps(data).encode()
        else:
            self.content_type = "text/plain"
            self.data = str(data).encode()