import os
from datetime import timedelta

from aiogram import Bot, F, Router, html
from aiogram.enums import ChatMemberStatus
from aiogram.filters import (
    JOIN_TRANSITION,
    BaseFilter,
    ChatMemberUpdatedFilter,
    Command,
    CommandObject,
)
from aiogram.types import ChatMemberUpdated, ChatPermissions, Message

from common.runner import run

router = Router(name="group")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "111111111").split(",")}
GROUPS = F.chat.type.in_({"group", "supergroup"})


class CanRestrict(BaseFilter):
    async def __call__(self, message: Message, bot: Bot) -> bool:
        member = await bot.get_chat_member(message.chat.id, message.from_user.id)
        if member.status == ChatMemberStatus.CREATOR:
            return True
        return (
            member.status == ChatMemberStatus.ADMINISTRATOR
            and member.can_restrict_members
        )


async def target_of(message: Message, bot: Bot):
    """Return the replied-to user if it is safe to punish them."""
    reply = message.reply_to_message
    if reply is None or reply.from_user is None:
        await message.answer("Reply to the user's message.")
        return None
    member = await bot.get_chat_member(message.chat.id, reply.from_user.id)
    if member.status in {ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR}:
        await message.answer("Admins cannot be restricted.")
        return None
    return reply.from_user


@router.message(Command("ban"), GROUPS, CanRestrict())
async def ban(message: Message, bot: Bot) -> None:
    if user := await target_of(message, bot):
        await bot.ban_chat_member(message.chat.id, user.id)
        await message.answer(f"Banned {html.quote(user.full_name)}")


@router.message(Command("mute"), GROUPS, CanRestrict())
async def mute(message: Message, command: CommandObject, bot: Bot) -> None:
    minutes = int(command.args) if (command.args or "").isdecimal() else 10
    minutes = max(1, min(minutes, 1440))
    if user := await target_of(message, bot):
        await bot.restrict_chat_member(
            message.chat.id,
            user.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=timedelta(minutes=minutes),
        )
        await message.answer(f"Muted for {minutes} minutes.")


@router.chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def welcome(event: ChatMemberUpdated) -> None:
    name = html.quote(event.new_chat_member.user.full_name)
    await event.answer(f"Welcome, {name}!")


@router.channel_post(F.text.startswith("#news"))
async def news(post: Message, bot: Bot) -> None:
    for admin_id in ADMIN_IDS:
        await bot.send_message(admin_id, f"New post in {html.quote(post.chat.title or '')}")


@router.message(Command("panel"), F.chat.type == "private", F.from_user.id.in_(ADMIN_IDS))
async def panel(message: Message, bot: Bot) -> None:
    me = await bot.get_me()
    await message.answer(f"Admin panel of @{me.username}")


if __name__ == "__main__":
    run(router)
