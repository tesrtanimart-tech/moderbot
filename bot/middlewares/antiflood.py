from __future__ import annotations

import time
from typing import Callable, Dict, Tuple

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class AntifloodMiddleware(BaseMiddleware):
    def __init__(self, burst: int, per_seconds: int) -> None:
        super().__init__()
        self.burst = burst
        self.per_seconds = per_seconds
        self._buckets: Dict[Tuple[int, int], list[float]] = {}

    async def __call__(self, handler: Callable, event: TelegramObject, data: dict):
        message = getattr(event, "message", None) or getattr(event, "callback_query", None)
        if not message or not getattr(message, "from_user", None):
            return await handler(event, data)

        user_id = message.from_user.id
        chat = getattr(message, "message", message)
        chat_id = getattr(chat, "chat", getattr(chat, "chat", None))
        chat_id = getattr(chat_id, "id", None)
        if chat_id is None:
            return await handler(event, data)

        key = (chat_id, user_id)
        now = time.monotonic()
        window_start = now - self.per_seconds
        bucket = self._buckets.setdefault(key, [])
        while bucket and bucket[0] < window_start:
            bucket.pop(0)
        bucket.append(now)

        if len(bucket) > self.burst:
            return  # silently drop

        return await handler(event, data)
