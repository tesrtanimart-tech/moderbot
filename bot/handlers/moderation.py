from __future__ import annotations

from datetime import timedelta
from typing import Optional

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, ChatPermissions

from ..utils.durations import parse_duration_to_seconds
from ..utils.targets import extract_target_user_id
from ..services.logging import get_logger


router = Router(name=__name__)
logger = get_logger(__name__)


async def is_user_admin(message: Message, user_id: int) -> bool:
    try:
        member = await message.chat.get_member(user_id)
        return member.is_chat_admin() or member.is_chat_creator()
    except Exception:
        return False


async def ensure_bot_admin(message: Message) -> bool:
    me = await message.bot.get_me()
    return await is_user_admin(message, me.id)


def parse_args(text: str) -> list[str]:
    parts = text.split(maxsplit=1)
    if len(parts) == 1:
        return []
    return parts[1].split()


@router.message(Command("ban"))
async def cmd_ban(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    target_id = await extract_target_user_id(message)
    if not target_id:
        return await message.reply("Укажите пользователя реплаем или text_mention.")

    args = parse_args(message.text or "")
    duration = None
    reason = None
    if args:
        maybe_seconds = parse_duration_to_seconds(args[0])
        if maybe_seconds:
            duration = maybe_seconds
            if len(args) > 1:
                reason = " ".join(args[1:])
        else:
            reason = " ".join(args)

    try:
        await message.chat.ban(user_id=target_id)
        if duration and duration > 0:
            await message.chat.unban(user_id=target_id, until_date=None)
            await message.chat.ban(user_id=target_id, until_date=message.date + timedelta(seconds=duration))
        await message.reply(f"Пользователь забанен. {('Причина: ' + reason) if reason else ''}")
    except Exception as e:
        logger.exception("Failed to ban")
        await message.reply("Не удалось забанить пользователя.")


@router.message(Command("unban"))
async def cmd_unban(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    target_id = await extract_target_user_id(message)
    if not target_id:
        return await message.reply("Укажите пользователя реплаем или text_mention.")

    try:
        await message.chat.unban(user_id=target_id)
        await message.reply("Бан снят.")
    except Exception:
        await message.reply("Не удалось снять бан.")


@router.message(Command("mute"))
async def cmd_mute(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    target_id = await extract_target_user_id(message)
    if not target_id:
        return await message.reply("Укажите пользователя реплаем или text_mention.")

    args = parse_args(message.text or "")
    duration = None
    reason = None
    if args:
        maybe_seconds = parse_duration_to_seconds(args[0])
        if maybe_seconds:
            duration = maybe_seconds
            if len(args) > 1:
                reason = " ".join(args[1:])
        else:
            reason = " ".join(args)

    try:
        permissions = ChatPermissions(can_send_messages=False, can_send_audios=False, can_send_documents=False,
                                      can_send_photos=False, can_send_videos=False, can_send_video_notes=False,
                                      can_send_voice_notes=False, can_send_polls=False, can_add_web_page_previews=False,
                                      can_change_info=False, can_invite_users=False, can_pin_messages=False)
        until = message.date + timedelta(seconds=duration) if duration and duration > 0 else None
        await message.chat.restrict(user_id=target_id, permissions=permissions, until_date=until)
        await message.reply(f"Пользователь в муте. {('Причина: ' + reason) if reason else ''}")
    except Exception:
        await message.reply("Не удалось выдать мут.")


@router.message(Command("unmute"))
async def cmd_unmute(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    target_id = await extract_target_user_id(message)
    if not target_id:
        return await message.reply("Укажите пользователя реплаем или text_mention.")

    try:
        permissions = ChatPermissions(can_send_messages=True, can_send_audios=True, can_send_documents=True,
                                      can_send_photos=True, can_send_videos=True, can_send_video_notes=True,
                                      can_send_voice_notes=True, can_send_polls=True, can_add_web_page_previews=True,
                                      can_change_info=False, can_invite_users=True, can_pin_messages=False)
        await message.chat.restrict(user_id=target_id, permissions=permissions)
        await message.reply("Мут снят.")
    except Exception:
        await message.reply("Не удалось снять мут.")


@router.message(Command("kick"))
async def cmd_kick(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    target_id = await extract_target_user_id(message)
    if not target_id:
        return await message.reply("Укажите пользователя реплаем или text_mention.")

    try:
        await message.chat.ban(user_id=target_id)
        await message.chat.unban(user_id=target_id)
        await message.reply("Пользователь исключен.")
    except Exception:
        await message.reply("Не удалось исключить пользователя.")


async def purge_messages(message: Message, count: int) -> int:
    if not message.reply_to_message:
        return 0
    start_id = message.reply_to_message.message_id
    end_id = message.message_id
    deleted = 0
    # Telegram API does not support bulk delete in groups for bots; deleting one by one
    for mid in range(end_id, max(end_id - count, start_id) - 1, -1):
        try:
            await message.chat.delete_message(mid)
            deleted += 1
        except Exception:
            pass
    return deleted


@router.message(Command("purge"))
async def cmd_purge(message: Message) -> None:
    if not await ensure_bot_admin(message):
        return await message.reply("Мне нужны права администратора.")

    if not message.from_user or not await is_user_admin(message, message.from_user.id):
        return await message.reply("Команда только для администраторов.")

    parts = (message.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        return await message.reply("Укажите количество сообщений: /purge 10 (реплаем на сообщение)")

    deleted = await purge_messages(message, int(parts[1]))
    await message.reply(f"Удалено сообщений: {deleted}")
