from aiogram import F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from todo.keyboards import TaskAction, task_list
from todo.repo import TaskRepo

router = Router(name="todo")


class NewTask(StatesGroup):
    title = State()


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Task bot.\n/new - add a task\n/tasks - your tasks\n/cancel")


@router.message(Command("cancel"), ~StateFilter(None))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Cancelled.")


@router.message(Command("new"))
async def new(message: Message, state: FSMContext) -> None:
    await state.set_state(NewTask.title)
    await message.answer("Send the task title.")


@router.message(NewTask.title, F.text, ~F.text.startswith("/"))
async def save(message: Message, state: FSMContext, tasks: TaskRepo) -> None:
    title = " ".join(message.text.split())
    if not 1 <= len(title) <= 100:
        await message.answer("Title must be 1 to 100 characters.")
        return
    await tasks.add(message.from_user.id, title)
    await state.clear()
    await message.answer("Task added. /tasks")


@router.message(Command("tasks"))
async def show(message: Message, tasks: TaskRepo) -> None:
    items, page, pages = await tasks.page(message.from_user.id, 0)
    if not items:
        await message.answer("No tasks yet. /new")
        return
    await message.answer("Your tasks:", reply_markup=task_list(items, page, pages))


@router.callback_query(TaskAction.filter())
async def act(query: CallbackQuery, callback_data: TaskAction, tasks: TaskRepo) -> None:
    user_id = query.from_user.id
    if callback_data.action != "page":
        method = tasks.toggle if callback_data.action == "toggle" else tasks.delete
        if not await method(user_id, callback_data.task_id):
            await query.answer("Task not found.", show_alert=True)
            return
    items, page, pages = await tasks.page(user_id, callback_data.page)
    text = "Your tasks:" if items else "No tasks left. /new"
    markup = task_list(items, page, pages)
    await query.message.edit_text(text, reply_markup=markup)
    await query.answer()
