# bot/bot.py
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Update

from config import settings
from bot.handlers import start_router, link_router, message_router, admin_router

logger = logging.getLogger(__name__)


bot = Bot(token=settings.BOT_TOKEN)

storage = MemoryStorage()

dp = Dispatcher(storage=storage)

dp.include_router(start_router)
dp.include_router(link_router)
dp.include_router(message_router)
dp.include_router(admin_router)


async def feed_update(data):
    update = Update.model_validate(data)

    await dp.feed_update(bot, update)
