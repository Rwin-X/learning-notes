from aiogram import F, Router, html
from aiogram.enums import ChatType
from aiogram.filters import BaseFilter, Command, CommandObject, CommandStart
from aiogram.types import LinkPreviewOptions, Message
from aiogram.utils.formatting import Bold, Code, Text, TextLink

from common.runner import run

router = Router(name="messages")
MAX_LENGTH = 4096


class IsPrivate(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return message.chat.type == ChatType.PRIVATE


def split_text(text: str, limit: int = MAX_LENGTH) -> list[str]:
    return [text[i:i + limit] for i in range(0, len(text), limit)]


@router.message(CommandStart(deep_link=True))
async def start_with_payload(message: Message, command: CommandObject) -> None:
    await message.answer(f"Referral code: {html.quote(command.args)}")


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Try /add 2 3, /format, or send a photo.")


@router.message(Command("add"))
async def add(message: Message, command: CommandObject) -> None:
    try:
        first, second = map(int, (command.args or "").split())
    except ValueError:
        await message.answer("Usage: /add 2 3", parse_mode=None)
        return
    await message.answer(f"Sum: {html.bold(str(first + second))}")


@router.message(Command("format"), IsPrivate())
async def formatting(message: Message) -> None:
    content = Text(
        Bold("Order"), " ", Code("A-100"), "\n",
        "Customer: ", message.from_user.first_name, "\n",
        TextLink("Telegram Bot API", url="https://core.telegram.org/bots/api"),
    )
    await message.answer(
        **content.as_kwargs(),
        link_preview_options=LinkPreviewOptions(is_disabled=True),
    )


@router.message(F.photo)
async def photo(message: Message) -> None:
    largest = message.photo[-1]
    await message.answer(f"Photo {largest.width}x{largest.height}")


@router.message(F.contact)
async def contact(message: Message) -> None:
    await message.answer("Contact received.")


@router.message(F.location)
async def location(message: Message) -> None:
    point = message.location
    await message.answer(f"Lat {point.latitude}, lon {point.longitude}")


@router.message(F.text.lower().contains("price"))
async def price(message: Message) -> None:
    await message.reply("See /start for the menu.")


@router.message(F.text)
async def long_echo(message: Message) -> None:
    for part in split_text(message.text):
        await message.answer(part, parse_mode=None)


if __name__ == "__main__":
    run(router)
