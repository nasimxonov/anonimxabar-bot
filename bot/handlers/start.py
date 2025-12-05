# bot/handlers/start.py
from aiogram import Router, types
from aiogram.filters import Command

from aiogram.enums.parse_mode import ParseMode


from aiogram.fsm.context import FSMContext

from bot.database import Database
from bot.handlers.message import MessageState

from config import settings

router = Router()
db = Database()


@router.message(Command("start"))
async def start_handler(message: types.Message, state: FSMContext):
    """Start komandasi handler"""
    user_id = message.from_user.id

    # Foydalanuvchini bazaga qo'shish
    db.add_or_update_user(user_id=user_id, username=message.from_user.username, first_name=message.from_user.first_name, last_name=message.from_user.last_name)

    # Agar start parametri bilan kelgan bo'lsa (link orqali)
    command_args = message.text.split()[1:] if len(message.text.split()) > 1 else []

    if command_args:
        link_code = command_args[0]
        link_owner = db.get_link_owner(link_code)

        if link_owner and link_owner != user_id:
            await message.answer("Murojaatingizni shu yerga yozing!")

            # State va data saqlash
            await state.set_state(MessageState.waiting_for_message)
            await state.update_data(link_code=link_code, link_owner=link_owner)
            return

        elif link_owner == user_id:
            await message.answer("❌ Siz o'zingizning linkingiz orqali kira olmaysiz!")
            return

        else:
            await message.answer("❌ Link yaroqsiz yoki muddati tugagan!")
            return

    link_code = db.generate_link(user_id)
    bot_username = settings.BOT_USERNAME

    link_url = f"https://t.me/{bot_username}?start={link_code}"

    await message.answer(
        "<b>Bu sizning shaxsiy havolangiz:</b>\n\n" + link_url + "\n\n<b>Ulashish orqali anonim suhbat quring!</b>",
        parse_mode=ParseMode.HTML,
    )
