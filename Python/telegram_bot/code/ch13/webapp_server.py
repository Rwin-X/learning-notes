import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from aiogram.utils.web_app import safe_parse_webapp_init_data
from aiohttp import web

BOT_TOKEN = web.AppKey("bot_token", str)
MAX_AGE = timedelta(hours=1)


async def index(request: web.Request) -> web.FileResponse:
    return web.FileResponse(Path(__file__).with_name("index.html"))


async def me(request: web.Request) -> web.Response:
    init_data = request.headers.get("X-Init-Data", "")
    try:
        data = safe_parse_webapp_init_data(request.app[BOT_TOKEN], init_data)
    except ValueError:
        return web.json_response({"error": "bad signature"}, status=401)
    if datetime.now(timezone.utc) - data.auth_date > MAX_AGE or data.user is None:
        return web.json_response({"error": "expired"}, status=401)
    return web.json_response({"id": data.user.id, "name": data.user.first_name})


def build_app(token: str) -> web.Application:
    app = web.Application()
    app[BOT_TOKEN] = token
    app.router.add_get("/", index)
    app.router.add_get("/api/me", me)
    return app


if __name__ == "__main__":
    # Put an HTTPS reverse proxy in front of this server.
    web.run_app(build_app(os.environ["BOT_TOKEN"]), host="127.0.0.1", port=8080)
