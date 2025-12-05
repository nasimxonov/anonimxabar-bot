
# bot/handlers/link.py
from aiogram import Router, types
from aiogram.filters import Command
from bot.database import Database
from config import settings

router = Router()
db = Database()

@router.message(Command("link"))
async def link_handler(message: types.Message):
    """Link yaratish komandasi"""
    user_id = message.from_user.id
    
    # Foydalanuvchini bazaga qo'shish
    db.add_or_update_user(
        user_id=user_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    # Yangi link yaratish
    link_code = db.generate_link(user_id)
    bot_username = settings.BOT_USERNAME
    
    link_url = f"https://t.me/{bot_username}?start={link_code}"
    
    await message.answer(
        "🔗 Sizning bog'lanish linkingiz:\n\n"
        f"{link_url}\n\n"
        "📤 Bu linkni boshqalar bilan baham ko'ring. "
        "Ular bu link orqali sizga anonym xabar yuborishlari mumkin.\n\n"
        "⚠️ Yangi link yaratilganda eski link bekor bo'ladi."
    )