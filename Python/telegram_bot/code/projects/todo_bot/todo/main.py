import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from todo.config import Settings
from todo.db import connect
from todo.handlers import router
from todo.repo import TaskRepo


def build_dispatcher(tasks: TaskRepo) -> Dispatcher:
    dp = Dispatcher(tasks=tasks)
    dp.include_router(router)
    return dp


async def main() -> None:
    settings = Settings()
    engine, sessions = await connect(settings.database_url)
    bot = Bot(settings.bot_token.get_secret_value())
    await bot.set_my_commands([
        BotCommand(command="new", description="Add a task"),
        BotCommand(command="tasks", description="Show tasks"),
        BotCommand(command="cancel", description="Cancel input"),
    ])
    try:
        await build_dispatcher(TaskRepo(sessions)).start_polling(bot)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
