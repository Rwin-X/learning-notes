import asyncio, io, json, os, sys, datetime, importlib.util
from unittest.mock import patch
from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.client.default import DefaultBotProperties
from aiogram.types import Update, Message, Chat, User

class Fake(BaseSession):
    def __init__(s): super().__init__(); s.sent=[]
    async def close(s): pass
    async def make_request(s, bot, method, timeout=None):
        s.sent.append(method)
        if method.__api_method__=="getMe": return User(id=1,is_bot=True,first_name="B",username="demo_bot")
        return True
    async def stream_content(s,*a,**k): yield b""

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

async def main():
    # ch01
    m=load("ch01/check_api.py","c1")
    class R(io.BytesIO):
        def __enter__(s): return s
        def __exit__(s,*a): pass
    os.environ["BOT_TOKEN"]="1:x"
    with patch("urllib.request.urlopen", lambda *a,**k: R(json.dumps({"ok":True,"result":{"id":1,"username":"demo_bot"}}).encode())): m.main()
    # ch04
    sys.path.insert(0,"ch04")
    os.environ["BOT_TOKEN"]="123456:abc"; os.environ["ADMIN_IDS"]="[5]"
    s=load("ch04/setup_bot.py","c4")
    f=Fake()
    with patch.object(s,"Bot",lambda token: Bot(token,session=f)): await s.main()
    cfg=s.Settings(); assert cfg.admin_ids==[5] and "abc" not in repr(cfg)
    sys.path.remove("ch04")
    # ch05
    sys.path.insert(0,"ch05")
    from bot.handlers import build_router
    f=Fake(); bot=Bot("123456:abc",session=f,default=DefaultBotProperties(parse_mode="HTML"))
    dp=Dispatcher(); about=load("ch05/exercise_about.py","ab"); root=build_router(); dp.include_router(about.router); dp.include_router(root)
    for i,t in enumerate(["/start","/help","/id","/about","<b>hi",None]):
        msg=Message(message_id=i,date=datetime.datetime.now(),chat=Chat(id=7,type="private"),from_user=User(id=7,is_bot=False,first_name="A<"),text=t)
        await dp.feed_update(bot,Update(update_id=i,message=msg))
    for x in f.sent: print(x.__api_method__, repr(x.text))
    load("ch05/ptb/echo_ptb.py","ptb").build_app("123456:abc"); print("ptb ok")
asyncio.run(main())
