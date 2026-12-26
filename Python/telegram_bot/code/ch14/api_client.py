import asyncio
import time

import aiohttp


class WeatherClient:
    """open-meteo client with timeout, retries and a small TTL cache."""

    URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, session: aiohttp.ClientSession, url: str = URL, ttl: int = 600) -> None:
        self.session, self.url, self.ttl = session, url, ttl
        self.cache: dict[tuple, tuple[float, float]] = {}

    async def temperature(self, lat: float, lon: float) -> float:
        key = (round(lat, 2), round(lon, 2))
        if (hit := self.cache.get(key)) and hit[0] > time.monotonic():
            return hit[1]
        params = {"latitude": key[0], "longitude": key[1], "current": "temperature_2m"}
        for attempt in range(3):
            try:
                timeout = aiohttp.ClientTimeout(total=5)
                async with self.session.get(self.url, params=params, timeout=timeout) as r:
                    r.raise_for_status()
                    value = (await r.json())["current"]["temperature_2m"]
                break
            except (aiohttp.ClientError, TimeoutError):
                if attempt == 2:
                    raise
                await asyncio.sleep(2 ** attempt)
        self.cache[key] = (time.monotonic() + self.ttl, value)
        return value
