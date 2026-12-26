import time
from collections import deque
from datetime import timedelta

from aiogram import BaseMiddleware, Bot
from aiogram.types import ChatPermissions, Message

from guard.access import is_admin


class AntiFlood(BaseMiddleware):
    def __init__(self, limit: int, period: float, clock=time.monotonic) -> None:
        self.limit, self.period, self.clock = limit, period, clock
        self.history: dict[tuple[int, int], deque[float]] = {}

    def is_flood(self, key: tuple[int, int]) -> bool:
        now = self.clock()
        queue = self.history.setdefault(key, deque())
        queue.append(now)
        while queue and now - queue[0] > self.period:
            queue.popleft()
        return len(queue) > self.limit

    async def __call__(self, handler, message: Message, data):
        group = message.chat.type in {"group", "supergroup"}
        if group and message.from_user and not message.sender_chat:
            key = (message.chat.id, message.from_user.id)
            if self.is_flood(key):
                bot: Bot = data["bot"]
                if not await is_admin(bot, *key):
                    await bot.restrict_chat_member(
                        *key,
                        permissions=ChatPermissions(can_send_messages=False),
                        until_date=timedelta(minutes=5),
                    )
                    self.history.pop(key, None)
                    await message.answer("Muted for 5 minutes: flooding.")
                    return None
        return await handler(message, data)
