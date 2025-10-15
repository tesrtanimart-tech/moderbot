from __future__ import annotations

from typing import Optional

from aiogram.types import Message


async def extract_target_user_id(message: Message) -> Optional[int]:
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    if message.entities:
        for ent in message.entities:
            if ent.type == "text_mention" and ent.user:
                return ent.user.id
            if ent.type == "mention":
                # Mentions like @username cannot be resolved reliably without extra API calls; skip here
                continue
    return None
