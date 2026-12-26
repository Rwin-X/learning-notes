from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter
from aiogram.types import Message

from guard.access import is_admin
from guard.repo import GuardRepo

router = Router(name="moderation")
router.message.filter(F.chat.type.in_({"group", "supergroup"}))
router.edited_message.filter(F.chat.type.in_({"group", "supergroup"}))


class HasLink(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        entities = message.entities or message.caption_entities or []
        return any(e.type in {"url", "text_link"} for e in entities)


@router.message(HasLink())
@router.edited_message(HasLink())
async def remove_link(message: Message, bot: Bot, guard: GuardRepo) -> None:
    if message.sender_chat and message.sender_chat.id == message.chat.id:
        return
    if not await guard.antilink(message.chat.id):
        return
    if message.from_user and await is_admin(bot, message.chat.id, message.from_user.id):
        return
    await message.delete()
