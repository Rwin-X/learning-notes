import asyncio
import logging

from aiogram import Bot, Dispatcher

from shop.config import Settings
from shop.db import connect
from shop.handlers import admin, payment, user
from shop.repo import ShopRepo


def build_dispatcher(settings: Settings, shop: ShopRepo) -> Dispatcher:
    dp = Dispatcher(settings=settings, shop=shop)
    # payment first: a successful payment must never be eaten by a form step.
    dp.include_routers(payment.router, admin.router, user.router)
    return dp


async def main() -> None:
    settings = Settings()
    engine, sessions = await connect(settings.database_url)
    bot = Bot(settings.bot_token.get_secret_value())
    try:
        await build_dispatcher(settings, ShopRepo(sessions)).start_polling(bot)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
