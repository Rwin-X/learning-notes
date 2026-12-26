"""Composition root: the only place that knows every concrete class."""
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage

from app.handlers import build_router
from app.memory_repo import MemoryTaskRepository
from app.services import TaskService


async def main() -> None:
    bot = Bot(os.environ["BOT_TOKEN"])
    storage = RedisStorage.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    # Redis locks keep one user's updates in order across several processes.
    dp = Dispatcher(storage=storage, events_isolation=storage.create_isolation())
    dp.include_router(build_router())
    await dp.start_polling(bot, tasks=TaskService(MemoryTaskRepository()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
