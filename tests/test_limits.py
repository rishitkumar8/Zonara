"""Check that one visitor cannot overload the API."""

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from zonara import api
from zonara.limits import MAX_JSON_BYTES, Limits


@pytest.fixture
def clock():
    return [0.0]


@pytest.fixture
def client(clock):
    app = FastAPI()
    app.add_middleware(Limits, requests_per_minute=2, clock=lambda: clock[0])

    @app.get("/health")
    def health():
        return "ok"

    @app.post("/size")
    async def size(request: Request):
        return len(await request.body())

    return TestClient(app)


def send(client, visitor="1.1.1.1", body=b"x"):
    return client.post("/size", content=body, headers={"x-forwarded-for": f"{visitor}, 9.9.9.9"})


def test_too_many_requests_are_refused_until_the_next_minute(client, clock):
    assert [send(client).status_code for _ in range(3)] == [200, 200, 429]
    assert send(client).headers["retry-after"] == "60"
    assert send(client, visitor="2.2.2.2").status_code == 200
    clock[0] = 60.0
    assert send(client).status_code == 200


def test_health_is_never_limited(client):
    assert {client.get("/health").status_code for _ in range(5)} == {200}


def test_large_bodies_are_refused_even_without_a_length_header(client):
    assert send(client, body=b"x" * MAX_JSON_BYTES).json() == MAX_JSON_BYTES
    chunks = (b"x" * 1000 for _ in range(MAX_JSON_BYTES // 1000 + 1))
    assert send(client, body=chunks).status_code == 413


def test_the_real_api_uses_the_limits():
    big = b" " * (MAX_JSON_BYTES + 1)
    assert TestClient(api.app).post("/check", content=big).status_code == 413
