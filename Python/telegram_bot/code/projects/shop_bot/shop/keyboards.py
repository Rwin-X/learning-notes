from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from shop.db import Product


class Buy(CallbackData, prefix="buy"):
    product_id: int


class Toggle(CallbackData, prefix="toggle"):
    product_id: int


def catalog(products: list[Product]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for p in products:
        builder.button(text=f"{p.title} ({p.price} Stars)", callback_data=Buy(product_id=p.id))
    return builder.adjust(1).as_markup()


def manage(products: list[Product]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for p in products:
        status = "on" if p.active else "off"
        builder.button(text=f"[{status}] {p.title}", callback_data=Toggle(product_id=p.id))
    return builder.adjust(1).as_markup()
