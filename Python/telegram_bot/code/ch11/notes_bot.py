import asyncio
import logging
import os

from aiogram import BaseMiddleware, Bot, Dispatcher, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.storage.base import BaseStorage
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from ch11 import repo
from ch11.db import make_engine, make_sessions

router = Router(name="notes")


class DbSessionMiddleware(BaseMiddleware):
    def __init__(self, sessions) -> None:
        self.sessions = sessions

    async def __call__(self, handler, event, data):
        async with self.sessions() as session:
            data["session"] = session
            return await handler(event, data)


@router.message(Command("add"))
async def add(message: Message, command: CommandObject, session: AsyncSession) -> None:
    if not command.args:
        await message.answer("Usage: /add your note")
        return
    user = message.from_user
    note = await repo.add_note(session, user.id, user.full_name, command.args)
    await message.answer(f"Saved as #{note.id}")


@router.message(Command("list"))
async def show(message: Message, session: AsyncSession) -> None:
    notes = await repo.list_notes(session, message.from_user.id)
    text = "\n".join(f"#{n.id} {n.text}" for n in notes) or "No notes."
    await message.answer(text[:4096])


@router.message(Command("del"))
async def remove(message: Message, command: CommandObject, session: AsyncSession) -> None:
    if not (command.args or "").isdecimal():
        await message.answer("Usage: /del 3")
        return
    ok = await repo.delete_note(session, message.from_user.id, int(command.args))
    await message.answer("Deleted." if ok else "Not found.")


def build_storage() -> BaseStorage:
    url = os.getenv("REDIS_URL")  # e.g. redis://localhost:6379/0
    return RedisStorage.from_url(url) if url else MemoryStorage()


async def main() -> None:
    engine = make_engine()
    router.message.middleware(DbSessionMiddleware(make_sessions(engine)))
    bot = Bot(os.environ["BOT_TOKEN"])
    dp = Dispatcher(storage=build_storage())
    dp.include_router(router)
    try:
        await dp.start_polling(bot)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
