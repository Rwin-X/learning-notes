import pytest

from ch09.form_bot import router as form_router
from ch15.security import ThrottleMiddleware, parse_amount
from harness import Client


@pytest.fixture(scope="module")
def client():
    return Client(form_router)


@pytest.mark.parametrize("raw, expected", [("5", 5), ("0", None), ("-1", None), ("x", None)])
def test_parse_amount(raw, expected):
    assert parse_amount(raw) == expected


def test_throttle_window():
    now = [0.0]
    throttle = ThrottleMiddleware(limit=2, period=10, clock=lambda: now[0])
    assert [throttle.allowed(1) for _ in range(3)] == [True, True, False]
    now[0] = 11
    assert throttle.allowed(1)


async def test_register_flow(client):
    for text in ["/register", "Sara", "25", "Yes"]:
        await client.send(text)
    assert client.texts()[-1] == "Saved."
