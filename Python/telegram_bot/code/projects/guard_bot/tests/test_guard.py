import pytest_asyncio
from aiogram import Router
from aiogram.types import ChatMemberMember, ChatMemberOwner, MessageEntity, User

from guard.antiflood import AntiFlood
from guard.config import Settings
from guard.db import connect
from guard.main import build_dispatcher
from guard.repo import GuardRepo
from harness import Client

BAD = User(id=2, is_bot=False, first_name="Spammer")


@pytest_asyncio.fixture(scope="module", loop_scope="module")
async def env():
    engine, sessions = await connect("sqlite+aiosqlite:///:memory:")
    repo = GuardRepo(sessions)
    settings = Settings(bot_token="123456:abc", flood_limit=100)
    client = Client(Router(), chat_type="supergroup", dp=build_dispatcher(settings, repo))

    async def make_request(bot, method, timeout=None):
        client.session.requests.append(method)
        if method.__api_method__ == "getChatMember":
            if method.user_id == client.user.id:
                return ChatMemberOwner(user=client.user, is_anonymous=False)
            return ChatMemberMember(user=BAD)
        return True

    client.session.make_request = make_request
    yield client, repo
    await engine.dispose()


async def test_three_warnings_ban(env):
    client, _ = env
    spam = client.message(text="spam", from_user=BAD)
    for _ in range(3):
        await client.send("/warn", reply_to_message=spam)
    assert client.methods().count("banChatMember") == 1


async def test_link_removed_until_disabled(env):
    client, _ = env
    link = dict(text="x.com", entities=[MessageEntity(type="url", offset=0, length=5)])
    await client.send(from_user=BAD, **link)
    assert client.methods().count("deleteMessage") == 1
    await client.send("/antilink off")
    await client.send(from_user=BAD, **link)
    assert client.methods().count("deleteMessage") == 1


def test_flood_window():
    now = [0.0]
    flood = AntiFlood(limit=2, period=5, clock=lambda: now[0])
    assert [flood.is_flood((1, 1)) for _ in range(3)] == [False, False, True]
    now[0] = 10
    assert not flood.is_flood((1, 1))
