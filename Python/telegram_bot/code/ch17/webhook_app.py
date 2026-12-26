import logging
import os

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

router = Router(name="webhook")
PATH = "/telegram/webhook"


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Running on a webhook.")


async def on_startup(bot: Bot, base_url: str, secret: str) -> None:
    await bot.set_webhook(base_url.rstrip("/") + PATH, secret_token=secret)


async def health(request: web.Request) -> web.Response:
    return web.json_response({"status": "ok"})


def build_app(bot: Bot, base_url: str, secret: str) -> web.Application:
    dp = Dispatcher(base_url=base_url, secret=secret)
    dp.include_router(router)
    dp.startup.register(on_startup)
    app = web.Application()
    app.router.add_get("/health", health)
    # Requests without the right secret header get 401.
    SimpleRequestHandler(dp, bot, secret_token=secret).register(app, path=PATH)
    setup_application(app, dp, bot=bot)
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    application = build_app(
        Bot(os.environ["BOT_TOKEN"]),
        os.environ["WEBHOOK_BASE"],       # https://bot.example.com
        os.environ["WEBHOOK_SECRET"],     # 1-256 chars: A-Z a-z 0-9 _ -
    )
    web.run_app(application, host="0.0.0.0", port=8080)
