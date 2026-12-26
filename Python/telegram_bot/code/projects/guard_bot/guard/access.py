"""Who may do what."""
from aiogram import Bot
from aiogram.enums import ChatMemberStatus
from aiogram.filters import BaseFilter
from aiogram.types import Message

ADMINS = {ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR}


async def is_admin(bot: Bot, chat_id: int, user_id: int) -> bool:
    return (await bot.get_chat_member(chat_id, user_id)).status in ADMINS


class Moderator(BaseFilter):
    async def __call__(self, message: Message, bot: Bot) -> bool:
        # An anonymous admin posts on behalf of the group itself.
        if message.sender_chat and message.sender_chat.id == message.chat.id:
            return True
        member = await bot.get_chat_member(message.chat.id, message.from_user.id)
        if member.status == ChatMemberStatus.CREATOR:
            return True
        return member.status == ChatMemberStatus.ADMINISTRATOR and member.can_restrict_members
