from aiogram import Router, html
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

router = Router(name="common")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    name = html.quote(message.from_user.first_name)
    await message.answer(f"Hello, {html.bold(name)}! Send me any message.")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer("/start - greeting\n/help - this text\n/id - your IDs")


@router.message(Command("id"))
async def cmd_id(message: Message) -> None:
    await message.answer(
        f"User ID: {message.from_user.id}\nChat ID: {message.chat.id}"
    )
