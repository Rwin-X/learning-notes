from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, LabeledPrice, Message

from shop.keyboards import Buy, catalog
from shop.repo import ShopRepo

router = Router(name="user")


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Welcome to the shop.\n/catalog\n/paysupport")


@router.message(Command("catalog"))
async def show_catalog(message: Message, shop: ShopRepo) -> None:
    products = await shop.products()
    if not products:
        await message.answer("The shop is empty.")
        return
    await message.answer("Products:", reply_markup=catalog(products))


@router.message(Command("paysupport"))
async def pay_support(message: Message) -> None:
    await message.answer("Send your order number to the shop owner.")


@router.callback_query(Buy.filter())
async def buy(query: CallbackQuery, callback_data: Buy, shop: ShopRepo) -> None:
    product = await shop.product(callback_data.product_id)
    if product is None or not product.active:
        await query.answer("Not available.", show_alert=True)
        return
    await query.message.answer_invoice(
        title=product.title,
        description=product.description,
        payload=f"product:{product.id}",
        currency="XTR",
        prices=[LabeledPrice(label=product.title, amount=product.price)],
    )
    await query.answer()
