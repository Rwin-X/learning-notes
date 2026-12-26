import logging
import time
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, ExceptionTypeFilter
from aiogram.types import ErrorEvent, Message, TelegramObject, Update

from common.runner import run

logger = logging.getLogger(__name__)
router = Router(name="middleware")


class TimingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        start = time.perf_counter()
        try:
            return await handler(event, data)
        finally:
            elapsed = (time.perf_counter() - start) * 1000
            logger.info("%s handled in %.1f ms", type(event).__name__, elapsed)


class RoleMiddleware(BaseMiddleware):
    def __init__(self, admin_ids: set[int]) -> None:
        self.admin_ids = admin_ids

    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        data["is_admin"] = bool(user and user.id in self.admin_ids)
        return await handler(event, data)


router.message.outer_middleware(TimingMiddleware())
router.message.middleware(RoleMiddleware(admin_ids={111111111}))


@router.message(Command("whoami"))
async def whoami(message: Message, is_admin: bool) -> None:
    await message.answer("admin" if is_admin else "user")


@router.message(Command("crash"))
async def crash(message: Message) -> None:
    raise ZeroDivisionError("demo error")


@router.error(ExceptionTypeFilter(TelegramAPIError))
async def telegram_error(event: ErrorEvent) -> None:
    logger.warning("Telegram API error: %s", event.exception)


@router.error()
async def any_error(event: ErrorEvent) -> None:
    update: Update = event.update
    logger.error("Update %s failed", update.update_id, exc_info=event.exception)
    if update.message:
        await update.message.answer("Something went wrong. Please try again.")


if __name__ == "__main__":
    run(router)
