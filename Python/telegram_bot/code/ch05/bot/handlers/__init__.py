from aiogram import Router

from . import common, echo


def build_router() -> Router:
    router = Router(name="root")
    # Order matters: the catch-all echo router must come last.
    router.include_routers(common.router, echo.router)
    return router
