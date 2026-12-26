import logging

from aiogram import F, Router
from aiogram.types import Message, PreCheckoutQuery

from shop.db import Product
from shop.repo import ShopRepo

router = Router(name="payment")
logger = logging.getLogger(__name__)


async def product_of(payload: str, shop: ShopRepo) -> Product | None:
    kind, _, raw_id = payload.partition(":")
    if kind != "product" or not raw_id.isdecimal():
        return None
    return await shop.product(int(raw_id))


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery, shop: ShopRepo) -> None:
    product = await product_of(query.invoice_payload, shop)
    ok = (
        product is not None and product.active
        and query.currency == "XTR" and query.total_amount == product.price
    )
    await query.answer(ok=ok, error_message=None if ok else "Price or product changed.")


@router.message(F.successful_payment)
async def paid(message: Message, shop: ShopRepo) -> None:
    payment = message.successful_payment
    product = await product_of(payment.invoice_payload, shop)
    if product is None:
        logger.error("Unknown paid payload, charge %s", payment.telegram_payment_charge_id)
        await message.answer("Payment received. Contact /paysupport.")
        return
    order = await shop.add_order(
        message.from_user.id, product.id, payment.total_amount,
        payment.telegram_payment_charge_id,
    )
    if order:  # a repeated update must not create a second order
        await message.answer(f"Order #{order.id}\n\n{product.content}", parse_mode=None)
