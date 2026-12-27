"""Stops one visitor from overloading the small server that the API runs on."""

import json
import time
from collections import Counter

REQUESTS_PER_MINUTE = 300  # dragging a cottage sends a few requests a second
MAX_JSON_BYTES = 20_000  # a project is under 1,000 bytes


class Limits:
    """ASGI middleware that limits request size, and requests per visitor each minute."""

    def __init__(self, app, requests_per_minute: int = REQUESTS_PER_MINUTE, clock=time.monotonic):
        self.app = app
        self.requests_per_minute = requests_per_minute
        self.clock = clock
        self.minute = None
        self.counts: Counter[str] = Counter()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] == "/health":
            return await self.app(scope, receive, send)

        minute = int(self.clock() // 60)
        if minute != self.minute:
            self.minute = minute
            self.counts.clear()
        visitor = _visitor(scope)
        self.counts[visitor] += 1
        if self.counts[visitor] > self.requests_per_minute:
            return await _refuse(send, 429, "Too many requests. Wait a minute and try again.")

        if scope["path"] in ("/read", "/plan"):  # they limit the PDF while receiving it
            return await self.app(scope, receive, send)

        # Count the body here, because a length header can be missing or wrong.
        body = bytearray()
        more = True
        while more:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body += message.get("body", b"")
            more = message.get("more_body", False)
            if len(body) > MAX_JSON_BYTES:
                return await _refuse(send, 413, "This request is too large.")

        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)


def _visitor(scope) -> str:
    """The web app's host puts the visitor's address first. Someone who calls the API directly
    can fake it, so this limit prevents accidents and simple abuse, not a determined attack."""
    for name, value in scope["headers"]:
        if name == b"x-forwarded-for":
            return value.decode("latin-1").split(",")[0].strip()[:64]
    return scope["client"][0] if scope.get("client") else ""


async def _refuse(send, status: int, detail: str) -> None:
    headers = [(b"content-type", b"application/json")]
    if status == 429:
        headers.append((b"retry-after", b"60"))
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": json.dumps({"detail": detail}).encode()})
