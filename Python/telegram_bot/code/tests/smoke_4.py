import asyncio, sys, logging
sys.path[:0] = [".", "tests", "ch18"]
from aiogram import Bot
from aiogram.types import Location
from aiohttp import web, ClientSession
from aiohttp.test_utils import TestClient, TestServer
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from harness import Client, FakeSession
from ch14.api_client import WeatherClient
from ch14 import weather_bot
from ch15.security import broadcast
from ch17.webhook_app import build_app, PATH
from app.handlers import build_router
from app.services import TaskService
from app.memory_repo import MemoryTaskRepository
import app.main


async def main():
    n = [0]
    async def fc(request):
        n[0] += 1
        if n[0] == 1: return web.Response(status=500)
        return web.json_response({"current": {"temperature_2m": 21.5}})
    api = web.Application(); api.router.add_get("/f", fc)
    async with TestServer(api) as server, ClientSession() as s:
        client = WeatherClient(s, url=str(server.make_url("/f")))
        sch = AsyncIOScheduler(timezone="UTC"); sch.start()
        c = Client(weather_bot.router, client=client, scheduler=sch)
        await c.send(location=Location(latitude=1, longitude=2))
        await c.send(location=Location(latitude=1, longitude=2))
        await c.send("/remind 5 tea"); await c.send("/remind x")
        print(c.texts(), n[0], len(sch.get_jobs()))
    c = Client(build_router(), tasks=TaskService(MemoryTaskRepository(), limit=1))
    for t in ["/task", "/task a", "/task b"]: await c.send(t)
    print(c.texts())
    sess = FakeSession(); bot = Bot("123456:abc", session=sess)
    print(await broadcast(bot, [1, 2], "x", rate=1000))
    wa = build_app(bot, "https://e.com", "s3cret")
    async with TestClient(TestServer(wa)) as http:
        upd = {"update_id": 1, "message": {"message_id": 1, "date": 0, "text": "/start", "chat": {"id": 1, "type": "private"}, "from": {"id": 1, "is_bot": False, "first_name": "a"}}}
        r1 = await http.post(PATH, json=upd)
        r2 = await http.post(PATH, json=upd, headers={"X-Telegram-Bot-Api-Secret-Token": "s3cret"})
        await asyncio.sleep(.2)
        print(r1.status, r2.status, [m.__api_method__ for m in sess.requests][-2:])

asyncio.run(main())
