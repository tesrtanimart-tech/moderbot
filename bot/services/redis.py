from __future__ import annotations

from typing import Optional

import redis.asyncio as redis


async def create_redis(url: str) -> redis.Redis:
    client: redis.Redis = redis.from_url(url, encoding="utf-8", decode_responses=True)
    # Simple ping to validate connection on startup; tolerate failure
    try:
        await client.ping()
    except Exception:
        pass
    return client
