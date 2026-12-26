"""Send three fake notifications, at most two at a time."""
import asyncio


async def notify(user_id: int, limit: asyncio.Semaphore) -> str:
    async with limit:
        await asyncio.sleep(0.3)
        if user_id == 2:
            raise ValueError("user blocked the bot")
        return f"sent to {user_id}"


async def main() -> None:
    limit = asyncio.Semaphore(2)
    results = await asyncio.gather(
        *(notify(uid, limit) for uid in (1, 2, 3)), return_exceptions=True
    )
    for result in results:
        print(repr(result))


if __name__ == "__main__":
    asyncio.run(main())
