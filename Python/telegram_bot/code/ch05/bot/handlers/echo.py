from aiogram import F, Router
from aiogram.types import Message

router = Router(name="echo")


@router.message(F.text)
async def echo_text(message: Message) -> None:
    # parse_mode=None: user text must not be parsed as HTML.
    await message.answer(message.text, parse_mode=None)


@router.message()
async def unsupported(message: Message) -> None:
    await message.answer("I can only repeat text messages for now.")
