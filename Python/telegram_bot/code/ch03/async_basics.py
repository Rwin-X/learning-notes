"""Sequential vs. concurrent coroutines, and how to handle blocking code."""
import asyncio
import time


async def fetch(name: str, delay: float) -> str:
    await asyncio.sleep(delay)  # stands in for a network request
    return f"{name} done"


def slow_sync_job() -> str:
    time.sleep(0.5)  # blocking call: it would freeze the event loop
    return "sync job done"


async def sequential() -> list[str]:
    return [await fetch("A", 0.5), await fetch("B", 0.5)]


async def concurrent() -> list[str]:
    return await asyncio.gather(fetch("A", 0.5), fetch("B", 0.5))


async def with_task_group() -> list[str]:
    async with asyncio.TaskGroup() as group:
        first = group.create_task(fetch("A", 0.5))
        second = group.create_task(asyncio.to_thread(slow_sync_job))
    return [first.result(), second.result()]


async def with_timeout() -> str:
    try:
        async with asyncio.timeout(0.2):
            return await fetch("slow", 1)
    except TimeoutError:
        return "timed out"


async def main() -> None:
    for job in (sequential, concurrent, with_task_group, with_timeout):
        start = time.perf_counter()
        result = await job()
        print(f"{job.__name__:16} {time.perf_counter() - start:.1f}s {result}")


if __name__ == "__main__":
    asyncio.run(main())
