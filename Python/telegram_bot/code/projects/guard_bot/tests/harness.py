"""A fake Telegram session, so handlers run without network or token."""
import datetime
import itertools

from aiogram import Bot, Dispatcher, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.types import CallbackQuery, Chat, Message, Update, User


class FakeSession(BaseSession):
    def __init__(self) -> None:
        super().__init__()
        self.requests = []
        self.replies = {}  # API method name -> value to return

    async def close(self) -> None:
        pass

    async def make_request(self, bot, method, timeout=None):
        self.requests.append(method)
        name = method.__api_method__
        if name in self.replies:
            return self.replies[name]
        if name == "getMe":
            return User(id=1, is_bot=True, first_name="Bot", username="demo_bot")
        return True

    async def stream_content(self, *args, **kwargs):
        yield b"data"


class Client:
    """One fake user talking to a dispatcher."""

    def __init__(self, router: Router, user_id: int = 7, chat_type: str = "private",
                 dp: Dispatcher | None = None, **data) -> None:
        self.session = FakeSession()
        self.bot = Bot("123456:abc", session=self.session,
                       default=DefaultBotProperties(parse_mode="HTML"))
        self.dp = dp or Dispatcher(**data)
        self.dp.include_router(router)
        self.user = User(id=user_id, is_bot=False, first_name="Sara")
        chat_id = user_id if chat_type == "private" else -100
        self.chat = Chat(id=chat_id, type=chat_type)
        self.ids = itertools.count(1)

    def message(self, **fields) -> Message:
        fields.setdefault("from_user", self.user)
        return Message(message_id=next(self.ids), date=datetime.datetime.now(),
                       chat=self.chat, **fields)

    async def feed(self, **event):
        return await self.dp.feed_update(self.bot, Update(update_id=next(self.ids), **event))

    async def send(self, text: str | None = None, **fields):
        await self.feed(message=self.message(text=text, **fields))

    async def click(self, data: str):
        query = CallbackQuery(id="1", from_user=self.user, chat_instance="x",
                              data=data, message=self.message(text="menu"))
        await self.feed(callback_query=query)

    def texts(self) -> list[str]:
        return [r.text for r in self.session.requests if getattr(r, "text", None)]

    def methods(self) -> list[str]:
        return [r.__api_method__ for r in self.session.requests]
