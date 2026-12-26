from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

from common.runner import run

router = Router(name="form")


class Registration(StatesGroup):
    name = State()
    age = State()
    confirm = State()


@router.message(Command("cancel"), ~StateFilter(None))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Cancelled.", reply_markup=ReplyKeyboardRemove())


@router.message(Command("register"))
async def begin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(Registration.name)
    await message.answer("What is your name?")


@router.message(Registration.name, F.text, ~F.text.startswith("/"))
async def get_name(message: Message, state: FSMContext) -> None:
    name = message.text.strip()
    if not 2 <= len(name) <= 50:
        await message.answer("Name must be 2 to 50 characters.")
        return
    await state.update_data(name=name)
    await state.set_state(Registration.age)
    await message.answer("How old are you?")


@router.message(Registration.age, F.text.regexp(r"^\d{1,3}$"))
async def get_age(message: Message, state: FSMContext) -> None:
    data = await state.update_data(age=int(message.text))
    await state.set_state(Registration.confirm)
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Yes"), KeyboardButton(text="No")]],
        resize_keyboard=True,
    )
    await message.answer(
        f"Name: {data['name']}\nAge: {data['age']}\nSave?",
        reply_markup=keyboard,
        parse_mode=None,
    )


@router.message(Registration.age)
async def bad_age(message: Message) -> None:
    await message.answer("Send digits only, for example 25.")


@router.message(Registration.confirm, F.text == "Yes")
async def save(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Saved.", reply_markup=ReplyKeyboardRemove())


@router.message(Registration.confirm, F.text == "No")
async def restart(message: Message, state: FSMContext) -> None:
    await message.answer("Let's start again.", reply_markup=ReplyKeyboardRemove())
    await begin(message, state)


if __name__ == "__main__":
    run(router)
