from aiogram import Bot
from aiogram.types import BotCommand


async def set_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Старт и проверка работы"),
        BotCommand(command="help", description="Справка"),
        BotCommand(command="ban", description="Бан участника"),
        BotCommand(command="unban", description="Снять бан"),
        BotCommand(command="mute", description="Мут участника"),
        BotCommand(command="unmute", description="Снять мут"),
        BotCommand(command="warn", description="Предупреждение участнику"),
        BotCommand(command="unwarn", description="Снять предупреждение"),
        BotCommand(command="warns", description="Посмотреть предупреждения"),
        BotCommand(command="kick", description="Кикнуть участника"),
        BotCommand(command="purge", description="Удалить сообщения (реплаем)"),
    ]
    await bot.set_my_commands(commands)
