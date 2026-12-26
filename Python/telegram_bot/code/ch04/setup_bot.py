"""Check the token and register the command menu."""
import asyncio

from aiogram import Bot
from aiogram.types import BotCommand

from config import Settings

COMMANDS = [
    BotCommand(command="start", description="Start the bot"),
    BotCommand(command="help", description="Show help"),
]


async def main() -> None:
    settings = Settings()
    async with Bot(token=settings.bot_token.get_secret_value()) as bot:
        me = await bot.get_me()
        await bot.set_my_commands(COMMANDS)
        print(f"@{me.username} is ready, {len(COMMANDS)} commands registered")


if __name__ == "__main__":
    asyncio.run(main())
