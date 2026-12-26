from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, TelegramObject

from shop.config import Settings
from shop.keyboards import Toggle, manage
from shop.repo import ShopRepo


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject, settings: Settings) -> bool:
        return event.from_user.id in settings.admin_ids


router = Router(name="admin")
router.message.filter(IsAdmin(), F.chat.type == "private")
router.callback_query.filter(IsAdmin())


class AddProduct(StatesGroup):
    title = State()
    description = State()
    price = State()
    content = State()


@router.message(Command("admin"))
async def panel(message: Message) -> None:
    await message.answer("/add\n/manage\n/orders\n/refund ORDER_ID\n/cancel")


@router.message(Command("cancel"), ~StateFilter(None))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Cancelled.")


@router.message(Command("add"))
async def add(message: Message, state: FSMContext) -> None:
    await state.set_state(AddProduct.title)
    await message.answer("Title (up to 32 characters)?")


@router.message(AddProduct.title, F.text.len() <= 32, ~F.text.startswith("/"))
async def title(message: Message, state: FSMContext) -> None:
    await state.update_data(title=message.text)
    await state.set_state(AddProduct.description)
    await message.answer("Description (up to 255 characters)?")


@router.message(AddProduct.description, F.text.len() <= 255, ~F.text.startswith("/"))
async def description(message: Message, state: FSMContext) -> None:
    await state.update_data(description=message.text)
    await state.set_state(AddProduct.price)
    await message.answer("Price in Stars (1-10000)?")


@router.message(AddProduct.price, F.text.regexp(r"^\d{1,5}$"))
async def price(message: Message, state: FSMContext) -> None:
    value = int(message.text)
    if not 1 <= value <= 10000:
        await message.answer("Price must be 1 to 10000.")
        return
    await state.update_data(price=value)
    await state.set_state(AddProduct.content)
    await message.answer("Text to deliver after payment?")


@router.message(AddProduct.content, F.text.len() <= 1000, ~F.text.startswith("/"))
async def content(message: Message, state: FSMContext, shop: ShopRepo) -> None:
    data = await state.update_data(content=message.text)
    product = await shop.add_product(**data)
    await state.clear()
    await message.answer(f"Product #{product.id} added.")


@router.message(StateFilter(AddProduct))
async def invalid(message: Message) -> None:
    await message.answer("Invalid input. Try again or /cancel.")


@router.message(Command("manage"))
async def show_manage(message: Message, shop: ShopRepo) -> None:
    products = await shop.products(only_active=False)
    await message.answer("Tap to switch on or off:", reply_markup=manage(products))


@router.callback_query(Toggle.filter())
async def toggle(query: CallbackQuery, callback_data: Toggle, shop: ShopRepo) -> None:
    if not await shop.toggle(callback_data.product_id):
        await query.answer("Not found.", show_alert=True)
        return
    products = await shop.products(only_active=False)
    await query.message.edit_reply_markup(reply_markup=manage(products))
    await query.answer("Updated")


@router.message(Command("orders"))
async def orders(message: Message, shop: ShopRepo) -> None:
    lines = [
        f"#{o.id} user={o.user_id} {o.amount} Stars{' (refunded)' if o.refunded else ''}"
        for o in await shop.orders()
    ]
    await message.answer("\n".join(lines) or "No orders.")


@router.message(Command("refund"))
async def refund(message: Message, command: CommandObject, shop: ShopRepo, bot: Bot) -> None:
    raw = command.args or ""
    order = await shop.order(int(raw)) if raw.isdecimal() else None
    if order is None or order.refunded:
        await message.answer("Order not found or already refunded.")
        return
    await bot.refund_star_payment(order.user_id, order.charge_id)
    await shop.mark_refunded(order.id)
    await message.answer("Refunded.")
