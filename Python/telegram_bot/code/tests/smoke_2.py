import asyncio, sys, io, logging
sys.path[:0] = [".", "tests"]
from aiogram.types import PhotoSize, Document, Voice, Contact, Location
from harness import Client
from ch06.messages_bot import router as r6, split_text
from ch07.keyboards_bot import router as r7
from ch08.files_bot import router as r8
from ch09.form_bot import router as r9
from ch10.middleware_bot import router as r10
from ch10.logging_setup import setup_logging


async def main():
    c = Client(r6)
    for t in ["/start abc", "/start", "/add 2 3", "/add x", "/format", "the price?", "hi"]:
        await c.send(t)
    await c.send(photo=[PhotoSize(file_id="a", file_unique_id="u", width=1, height=2)])
    await c.send(contact=Contact(phone_number="1", first_name="a"))
    await c.send(location=Location(latitude=1, longitude=2))
    print(c.texts()); assert len(split_text("a" * 5000)) == 2

    c = Client(r7)
    for t in ["/start", "Catalog", "/catalog", "Hide menu"]:
        await c.send(t)
    await c.click("page:2"); await c.click("pick:3"); await c.click("pick:99")
    print(c.methods())

    c = Client(r8)
    await c.send("/report"); await c.send("/logo"); await c.send("/album")
    await c.send(document=Document(file_id="f", file_unique_id="u1", file_name="a.exe"))
    c.session.replies["getFile"] = __import__("aiogram").types.File(file_id="f", file_unique_id="u2", file_path="x")
    await c.send(document=Document(file_id="f", file_unique_id="u2", file_name="../a.txt", file_size=4))
    await c.send(voice=Voice(file_id="v", file_unique_id="v", duration=3))
    print(c.methods(), c.texts())

    c = Client(r9)
    for t in ["/register", "A", "Sara", "old", "25", "No", "Sara", "30", "Yes", "/register", "/cancel"]:
        await c.send(t)
    print(c.texts())

    c = Client(r10)
    await c.send("/whoami"); await c.send("/crash")
    print(c.texts())
    setup_logging("/tmp/t.log")

asyncio.run(main())
