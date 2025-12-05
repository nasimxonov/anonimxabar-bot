# bot/handlers/admin.py
from aiogram import Router, types
from aiogram.filters import Command
from bot.database import Database

router = Router()
db = Database()

# Bu yerda admin ID larini sozlash kerak
ADMIN_IDS = [123456789]  # O'z admin ID laringizni qo'shing


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


@router.message(Command("admin"))
async def admin_panel(message: types.Message):
    """Admin panel"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    await message.answer("🔧 Admin Panel\n\n" "Komandalar:\n" "/setpremium <user_id> - Premium berish\n" "/removepremium <user_id> - Premium olish\n" "/userinfo <user_id> - Foydalanuvchi ma'lumotlari")


@router.message(Command("setpremium"))
async def set_premium(message: types.Message):
    """Premium status berish"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    args = message.text.split()[1:]
    if not args:
        await message.answer("❌ Foydalanuvchi ID sini kiriting!\nMisol: /setpremium 123456789")
        return

    try:
        user_id = int(args[0])
        db.set_premium_status(user_id, True)
        await message.answer(f"✅ Foydalanuvchi {user_id} ga premium status berildi!")
    except ValueError:
        await message.answer("❌ Noto'g'ri ID formati!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")


@router.message(Command("removepremium"))
async def remove_premium(message: types.Message):
    """Premium statusni olish"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    args = message.text.split()[1:]
    if not args:
        await message.answer("❌ Foydalanuvchi ID sini kiriting!\nMisol: /removepremium 123456789")
        return

    try:
        user_id = int(args[0])
        db.set_premium_status(user_id, False)
        await message.answer(f"✅ Foydalanuvchi {user_id} dan premium status olindi!")
    except ValueError:
        await message.answer("❌ Noto'g'ri ID formati!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")


@router.message(Command("userinfo"))
async def user_info(message: types.Message):
    """Foydalanuvchi ma'lumotlari"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqlari yo'q!")
        return

    args = message.text.split()[1:]
    if not args:
        await message.answer("❌ Foydalanuvchi ID sini kiriting!\nMisol: /userinfo 123456789")
        return

    try:
        user_id = int(args[0])
        user = db.get_user(user_id)

        if not user:
            await message.answer("❌ Foydalanuvchi topilmadi!")
            return

        info = "👤 Foydalanuvchi ma'lumotlari:\n\n"
        info += f"🆔 ID: {user['user_id']}\n"
        info += f"👤 Username: @{user['username'] or 'N/A'}\n"
        info += f"📝 Ism: {user['first_name'] or 'N/A'}\n"
        info += f"📝 Familya: {user['last_name'] or 'N/A'}\n"
        info += f"⭐ Premium: {'✅ Ha' if user['is_premium'] else '❌ Yo`q'}\n"
        info += f"📅 Qo'shilgan: {user['created_at']}"

        await message.answer(info)
    except ValueError:
        await message.answer("❌ Noto'g'ri ID formati!")
    except Exception as e:
        await message.answer(f"❌ Xatolik: {str(e)}")
