from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from ..services.logging import get_logger

router = Router(name=__name__)
logger = get_logger(__name__)


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.reply("Бот- модератор активен. Добавьте меня в чат и выдайте права администратора.")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.reply(
        "Доступные команды:\n"
        "/ban [реплаем] [время] [причина] — бан участника\n"
        "/unban [реплаем] — снять бан\n"
        "/mute [реплаем] [время] [причина] — мут участника\n"
        "/unmute [реплаем] — снять мут\n"
        "/warn [реплаем] [причина] — выдать предупреждение\n"
        "/unwarn [реплаем] — снять предупреждение\n"
        "/warns [реплаем] — список предупреждений\n"
        "/kick [реплаем] — исключить из чата\n"
        "/purge [реплаем] N — удалить N сообщений выше\n"
    )
