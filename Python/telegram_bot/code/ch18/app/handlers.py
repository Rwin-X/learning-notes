from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from app.services import LimitReached, TaskService


def build_router() -> Router:
    router = Router(name="tasks")

    @router.message(Command("task"))
    async def create(message: Message, command: CommandObject, tasks: TaskService) -> None:
        try:
            task = await tasks.create(message.from_user.id, command.args or "")
        except ValueError:
            await message.answer("Usage: /task buy bread")
        except LimitReached:
            await message.answer("Task limit reached.")
        else:
            await message.answer(f"Task #{task.id} created.")

    return router
