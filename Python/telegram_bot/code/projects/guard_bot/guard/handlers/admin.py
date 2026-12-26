from datetime import timedelta

from aiogram import Bot, F, Router, html
from aiogram.filters import Command, CommandObject
from aiogram.types import ChatPermissions, Message, User

from guard.access import Moderator, is_admin
from guard.config import Settings
from guard.repo import GuardRepo

router = Router(name="admin")
router.message.filter(F.chat.type.in_({"group", "supergroup"}))


async def target_of(message: Message, bot: Bot) -> User | None:
    reply = message.reply_to_message
    if reply is None or reply.from_user is None or reply.sender_chat:
        await message.answer("Reply to a member's message.")
        return None
    if await is_admin(bot, message.chat.id, reply.from_user.id):
        await message.answer("Admins cannot be punished.")
        return None
    return reply.from_user


@router.message(Command("warn"), Moderator())
async def warn(message: Message, bot: Bot, guard: GuardRepo, settings: Settings) -> None:
    if not (user := await target_of(message, bot)):
        return
    count = await guard.warn(message.chat.id, user.id)
    name = html.quote(user.full_name)
    if count >= settings.warn_limit:
        await bot.ban_chat_member(message.chat.id, user.id)
        await guard.reset(message.chat.id, user.id)
        await message.answer(f"{name} was banned.", parse_mode="HTML")
    else:
        await message.answer(f"{name}: warning {count}/{settings.warn_limit}", parse_mode="HTML")


@router.message(Command("unwarn"), Moderator())
async def unwarn(message: Message, bot: Bot, guard: GuardRepo) -> None:
    if user := await target_of(message, bot):
        await guard.reset(message.chat.id, user.id)
        await message.answer("Warnings cleared.")


@router.message(Command("mute"), Moderator())
async def mute(message: Message, command: CommandObject, bot: Bot) -> None:
    raw = command.args or "10"
    minutes = max(1, min(int(raw), 1440)) if raw.isdecimal() else 10
    if user := await target_of(message, bot):
        await bot.restrict_chat_member(
            message.chat.id, user.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=timedelta(minutes=minutes),
        )
        await message.answer(f"Muted for {minutes} minutes.")


@router.message(Command("ban"), Moderator())
async def ban(message: Message, bot: Bot) -> None:
    if user := await target_of(message, bot):
        await bot.ban_chat_member(message.chat.id, user.id)
        await message.answer("Banned.")


@router.message(Command("antilink"), Moderator())
async def antilink(message: Message, command: CommandObject, guard: GuardRepo) -> None:
    if command.args not in {"on", "off"}:
        await message.answer("Usage: /antilink on|off")
        return
    await guard.set_antilink(message.chat.id, command.args == "on")
    await message.answer(f"Anti-link is {command.args}.")
