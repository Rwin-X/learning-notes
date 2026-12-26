import asyncio
import logging

from aiogram import Bot, Dispatcher

from guard.antiflood import AntiFlood
from guard.config import Settings
from guard.db import connect
from guard.handlers import admin, moderation, welcome
from guard.repo import GuardRepo


def build_dispatcher(settings: Settings, guard: GuardRepo) -> Dispatcher:
    dp = Dispatcher(settings=settings, guard=guard)
    dp.message.outer_middleware(AntiFlood(settings.flood_limit, settings.flood_period))
    # moderation first, so a command that carries a link is checked too.
    dp.include_routers(moderation.router, admin.router, welcome.router)
    return dp


async def main() -> None:
    settings = Settings()
    engine, sessions = await connect(settings.database_url)
    bot = Bot(settings.bot_token.get_secret_value())
    try:
        await build_dispatcher(settings, GuardRepo(sessions)).start_polling(bot)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
