import asyncio
import logging
import sys
from contextlib import suppress

import orjson
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.memory import MemoryStorage

from .config import settings
from .routers import setup_routers
from .services.commands import set_bot_commands
from .services.logging import configure_logging
from .services.redis import create_redis


async def main() -> None:
    configure_logging(settings.LOG_LEVEL)

    bot = Bot(token=settings.BOT_TOKEN, parse_mode=ParseMode.HTML, default=orjson)

    redis = None
    storage = MemoryStorage()
    if settings.REDIS_URL:
        redis = await create_redis(settings.REDIS_URL)
        storage = RedisStorage(redis=redis)

    dp = Dispatcher(storage=storage)
    setup_routers(dp)

    await set_bot_commands(bot)

    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
        if redis is not None:
            with suppress(Exception):
                await redis.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")
