import logging
import os

from aiogram import Bot, F, Router, html
from aiogram.filters import Command
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
    WebAppInfo,
)

from common.runner import run

router = Router(name="features")
logger = logging.getLogger(__name__)
PRICE_STARS = 10
PAYLOAD = "premium-v1"
GREETINGS = ["Hello!", "Good morning!", "Good night!"]


@router.inline_query()
async def search(query: InlineQuery) -> None:
    needle = query.query.strip().lower()
    results = [
        InlineQueryResultArticle(
            id=str(index),
            title=text,
            input_message_content=InputTextMessageContent(message_text=text),
        )
        for index, text in enumerate(GREETINGS)
        if needle in text.lower()
    ]
    await query.answer(results, cache_time=30, is_personal=False)


@router.message(Command("buy"))
async def buy(message: Message) -> None:
    await message.answer_invoice(
        title="Premium",
        description="Demo premium access",
        payload=PAYLOAD,
        currency="XTR",  # Telegram Stars; no provider_token
        prices=[LabeledPrice(label="Premium", amount=PRICE_STARS)],
    )


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery) -> None:
    ok = (
        query.invoice_payload == PAYLOAD
        and query.currency == "XTR"
        and query.total_amount == PRICE_STARS
    )
    # Telegram waits at most 10 seconds for this answer.
    await query.answer(ok=ok, error_message=None if ok else "Invoice expired.")


@router.message(F.successful_payment)
async def paid(message: Message) -> None:
    charge_id = message.successful_payment.telegram_payment_charge_id
    logger.info("Paid by %s, charge %s", message.from_user.id, charge_id)
    await message.answer(f"Thank you! Receipt: {html.code(charge_id)}")


@router.message(Command("paysupport"))
async def pay_support(message: Message) -> None:
    await message.answer("For payment issues, send your receipt ID to the bot owner.")


@router.message(Command("refund"))
async def refund(message: Message, bot: Bot) -> None:
    admin = int(os.getenv("ADMIN_ID", "111111111"))
    parts = message.text.split()
    if message.from_user.id != admin or len(parts) != 3 or not parts[1].isdecimal():
        return
    await bot.refund_star_payment(int(parts[1]), parts[2])
    await message.answer("Refunded.")


@router.message(Command("app"), F.chat.type == "private")
async def open_app(message: Message) -> None:
    url = os.getenv("WEBAPP_URL", "https://example.com/")
    button = InlineKeyboardButton(text="Open app", web_app=WebAppInfo(url=url))
    await message.answer("Mini App:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[button]]))


if __name__ == "__main__":
    run(router)
