"""A per-user cooldown stored in Redis (atomic SET NX EX)."""
from redis.asyncio import Redis


async def allow(redis: Redis, user_id: int, seconds: int = 5) -> bool:
    return bool(await redis.set(f"cooldown:{user_id}", 1, nx=True, ex=seconds))
