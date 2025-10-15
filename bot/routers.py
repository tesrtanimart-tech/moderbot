from aiogram import Dispatcher

from .handlers.basic import router as basic_router
from .handlers.moderation import router as moderation_router
from .handlers.automod import router as automod_router
from .middlewares.antiflood import AntifloodMiddleware
from .services.logging import get_logger
from .config import settings


logger = get_logger(__name__)


def setup_routers(dp: Dispatcher) -> None:
    dp.include_router(basic_router)
    dp.include_router(moderation_router)
    dp.include_router(automod_router)

    if settings.ANTIFLOOD_ENABLED:
        dp.update.middleware(AntifloodMiddleware(
            burst=settings.ANTIFLOOD_BURST,
            per_seconds=settings.ANTIFLOOD_PER_SECONDS,
        ))
