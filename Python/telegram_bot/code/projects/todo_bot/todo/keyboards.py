from typing import Literal

from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from todo.db import Task


class TaskAction(CallbackData, prefix="task"):
    action: Literal["toggle", "delete", "page"]
    task_id: int = 0
    page: int = 0


def button(text: str, **data) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=TaskAction(**data).pack())


def task_list(tasks: list[Task], page: int, pages: int) -> InlineKeyboardMarkup:
    rows = []
    for task in tasks:
        mark = "[x]" if task.done else "[ ]"
        rows.append([
            button(f"{mark} {task.title}", action="toggle", task_id=task.id, page=page),
            button("Delete", action="delete", task_id=task.id, page=page),
        ])
    nav = []
    if page > 0:
        nav.append(button("< Prev", action="page", page=page - 1))
    if page < pages - 1:
        nav.append(button("Next >", action="page", page=page + 1))
    if nav:
        rows.append(nav)
    return InlineKeyboardMarkup(inline_keyboard=rows)
