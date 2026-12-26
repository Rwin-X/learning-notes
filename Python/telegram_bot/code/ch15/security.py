import asyncio
import re
import time
from collections.abc import Iterable

from aiogram import BaseMiddleware, Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter

USERNAME = re.compile(r"[A-Za-z0-9_]{5,32}")


def parse_amount(raw: str, maximum: int = 1_000_000) -> int | None:
    raw = raw.strip()
    if not raw.isdecimal() or len(raw) > 9:
        return None
    value = int(raw)
    return value if 0 < value <= maximum else None


def valid_username(raw: str) -> bool:
    return USERNAME.fullmatch(raw) is not None


class ThrottleMiddleware(BaseMiddleware):
    """Allow `limit` events per `period` seconds for each user."""

    def __init__(self, limit: int = 5, period: float = 10, clock=time.monotonic) -> None:
        self.limit, self.period, self.clock = limit, period, clock
        self.hits: dict[int, list[float]] = {}

    def allowed(self, user_id: int) -> bool:
        now = self.clock()
        recent = [t for t in self.hits.get(user_id, []) if now - t < self.period]
        if len(recent) < self.limit:
            recent.append(now)
            self.hits[user_id] = recent
            return True
        self.hits[user_id] = recent
        return False

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        if user and not self.allowed(user.id):
            return None
        return await handler(event, data)


async def broadcast(bot: Bot, user_ids: Iterable[int], text: str, rate: int = 20) -> int:
    sent = 0
    for user_id in user_ids:
        for _ in range(3):
            try:
                await bot.send_message(user_id, text, parse_mode=None)
                sent += 1
                break
            except TelegramRetryAfter as error:
                await asyncio.sleep(error.retry_after)
            except TelegramForbiddenError:
                break  # the user blocked the bot: remove them from your list
        await asyncio.sleep(1 / rate)
    return sent
