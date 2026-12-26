from aiogram import Router, html
from aiogram.filters import JOIN_TRANSITION, ChatMemberUpdatedFilter
from aiogram.types import ChatMemberUpdated

router = Router(name="welcome")


@router.chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def welcome(event: ChatMemberUpdated) -> None:
    name = html.quote(event.new_chat_member.user.full_name)
    await event.answer(f"Welcome, {name}! No links, no flooding.", parse_mode="HTML")
