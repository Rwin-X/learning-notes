from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from common.runner import run

router = Router(name="keyboards")
ITEMS = [f"Item {n}" for n in range(1, 13)]
PAGE_SIZE = 5


class Page(CallbackData, prefix="page"):
    number: int


class Pick(CallbackData, prefix="pick"):
    index: int


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Catalog"), KeyboardButton(text="Hide menu")],
            [KeyboardButton(text="Share phone", request_contact=True)],
        ],
        resize_keyboard=True,
    )


def catalog(page: int) -> InlineKeyboardMarkup:
    last = (len(ITEMS) - 1) // PAGE_SIZE
    page = max(0, min(page, last))
    builder = InlineKeyboardBuilder()
    start = page * PAGE_SIZE
    for index, title in enumerate(ITEMS[start:start + PAGE_SIZE], start):
        builder.button(text=title, callback_data=Pick(index=index))
    builder.adjust(1)
    nav = InlineKeyboardBuilder()
    if page > 0:
        nav.button(text="< Prev", callback_data=Page(number=page - 1))
    if page < last:
        nav.button(text="Next >", callback_data=Page(number=page + 1))
    builder.attach(nav)
    return builder.as_markup()


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Choose an option:", reply_markup=main_menu())


@router.message(F.text == "Catalog")
@router.message(Command("catalog"))
async def show_catalog(message: Message) -> None:
    await message.answer("Catalog:", reply_markup=catalog(0))


@router.message(F.text == "Hide menu")
async def hide(message: Message) -> None:
    await message.answer("Menu hidden.", reply_markup=ReplyKeyboardRemove())


@router.callback_query(Page.filter())
async def turn_page(query: CallbackQuery, callback_data: Page) -> None:
    await query.message.edit_reply_markup(reply_markup=catalog(callback_data.number))
    await query.answer()


@router.callback_query(Pick.filter())
async def pick(query: CallbackQuery, callback_data: Pick) -> None:
    # Callback data comes from the client: always check the range.
    if not 0 <= callback_data.index < len(ITEMS):
        await query.answer("Unknown item", show_alert=True)
        return
    await query.answer(f"You picked {ITEMS[callback_data.index]}")


if __name__ == "__main__":
    run(router)
