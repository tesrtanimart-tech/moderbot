from __future__ import annotations

import re
from typing import Iterable

from aiogram import Router, F
from aiogram.types import Message

from ..services.logging import get_logger

router = Router(name=__name__)
logger = get_logger(__name__)


BAD_LINK_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?i)\b(t\.me|telegram\.me)/joinchat/\S+"),
    re.compile(r"(?i)\bdiscord\.gg/\S+"),
]


def contains_bad_link(text: str) -> bool:
    for pattern in BAD_LINK_PATTERNS:
        if pattern.search(text):
            return True
    return False


@router.message(F.text)
async def auto_delete_bad_links(message: Message) -> None:
    text = message.text or message.caption or ""
    if not text:
        return
    if contains_bad_link(text):
        try:
            await message.delete()
        except Exception:
            pass
