import asyncio
import logging
import os
from datetime import datetime, timedelta, timezone

import aiohttp
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from ch14.api_client import WeatherClient

router = Router(name="weather")


@router.message(F.location)
async def weather(message: Message, client: WeatherClient) -> None:
    point = message.location
    try:
        value = await client.temperature(point.latitude, point.longitude)
    except (aiohttp.ClientError, TimeoutError):
        await message.answer("Weather service is unavailable.")
        return
    await message.answer(f"Temperature: {value} C")


async def send_reminder(bot: Bot, chat_id: int, text: str) -> None:
    await bot.send_message(chat_id, f"Reminder: {text}", parse_mode=None)


@router.message(Command("remind"))
async def remind(message: Message, command: CommandObject, bot: Bot,
                 scheduler: AsyncIOScheduler) -> None:
    minutes, _, text = (command.args or "").partition(" ")
    if not (minutes.isdecimal() and 1 <= int(minutes) <= 10080 and text):
        await message.answer("Usage: /remind 10 drink water", parse_mode=None)
        return
    run_at = datetime.now(timezone.utc) + timedelta(minutes=int(minutes))
    scheduler.add_job(send_reminder, "date", run_date=run_at,
                      args=(bot, message.chat.id, text), misfire_grace_time=60)
    await message.answer("Reminder set.")


async def main() -> None:
    bot = Bot(os.environ["BOT_TOKEN"])
    dp = Dispatcher()
    dp.include_router(router)
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.start()
    async with aiohttp.ClientSession() as session:
        try:
            await dp.start_polling(bot, client=WeatherClient(session), scheduler=scheduler)
        finally:
            scheduler.shutdown(wait=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
