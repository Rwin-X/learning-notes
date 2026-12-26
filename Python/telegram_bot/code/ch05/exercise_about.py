from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router(name="about")


@router.message(Command("about"))
async def cmd_about(message: Message) -> None:
    await message.answer("I am a demo bot built with aiogram 3.")
