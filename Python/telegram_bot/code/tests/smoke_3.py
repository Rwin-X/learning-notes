import asyncio, sys, datetime, hashlib, hmac, json, time
from urllib.parse import urlencode
sys.path[:0] = [".", "tests"]
from aiogram import Router
from aiogram.types import *
from aiohttp.test_utils import TestClient, TestServer
from fakeredis import FakeAsyncRedis
from harness import Client
from ch11 import notes_bot
from ch11.db import make_engine, make_sessions
from ch11.models import Base
from ch11.cache import allow
from ch12.group_bot import router as r12
from ch13.features_bot import router as r13
from ch13.webapp_server import build_app


async def main():
    engine = make_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    notes_bot.router.message.middleware(notes_bot.DbSessionMiddleware(make_sessions(engine)))
    c = Client(notes_bot.router)
    for t in ["/add", "/add milk", "/list", "/del 1", "/del 1", "/del x", "/list"]:
        await c.send(t)
    print(c.texts()); await engine.dispose()
    r = FakeAsyncRedis(); print(await allow(r, 1), await allow(r, 1))

    c = Client(r12, user_id=111111111, chat_type="supergroup")
    boss = c.user; bad = User(id=2, is_bot=False, first_name="<x>")
    async def member(bot, method, timeout=None):
        c.session.requests.append(method)
        if method.__api_method__ == "getChatMember":
            if method.user_id == boss.id: return ChatMemberOwner(user=boss, is_anonymous=False)
            return ChatMemberMember(user=bad)
        if method.__api_method__ == "getMe":
            return User(id=1, is_bot=True, first_name="B", username="demo_bot")
        return True
    c.session.make_request = member
    reply = c.message(text="spam", from_user=bad)
    await c.send("/ban", reply_to_message=reply)
    await c.send("/mute 5", reply_to_message=reply)
    await c.send("/ban")
    await c.feed(chat_member=ChatMemberUpdated(chat=c.chat, from_user=bad, date=datetime.datetime.now(),
        old_chat_member=ChatMemberLeft(user=bad), new_chat_member=ChatMemberMember(user=bad)))
    await c.feed(channel_post=Message(message_id=9, date=datetime.datetime.now(), chat=Chat(id=-5, type="channel", title="N"), text="#news x"))
    c.chat = Chat(id=boss.id, type="private"); await c.send("/panel")
    print(c.methods()); print(c.texts())

    c = Client(r13, user_id=111111111)
    await c.feed(inline_query=InlineQuery(id="1", from_user=c.user, query="good", offset=""))
    await c.send("/buy"); await c.send("/app"); await c.send("/paysupport")
    await c.feed(pre_checkout_query=PreCheckoutQuery(id="1", from_user=c.user, currency="XTR", total_amount=10, invoice_payload="premium-v1"))
    await c.send(successful_payment=SuccessfulPayment(currency="XTR", total_amount=10, invoice_payload="premium-v1", telegram_payment_charge_id="ch1", provider_payment_charge_id=""))
    await c.send("/refund 7 ch1")
    print(c.methods())

    token = "123456:abc"
    f = {"auth_date": str(int(time.time())), "user": json.dumps({"id": 7, "first_name": "Sara"})}
    check = "\n".join(f"{k}={v}" for k, v in sorted(f.items()))
    key = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    f["hash"] = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    async with TestClient(TestServer(build_app(token))) as http:
        for h in [urlencode(f), "bad"]:
            res = await http.get("/api/me", headers={"X-Init-Data": h}); print(res.status, await res.json())
        print((await http.get("/")).status)

asyncio.run(main())
