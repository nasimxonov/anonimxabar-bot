from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from bot.database import Database
from bot.states import MessageState, ReplyState


from aiogram.enums.parse_mode import ParseMode
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

router = Router()
db = Database()


def reply_keyboard(sender_id: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔁 Javob yozish", callback_data=f"reply_{sender_id}"),
            ],
        ],
    )


@router.message(MessageState.waiting_for_message)
async def forward_to_admin(message: types.Message, state: FSMContext):
    data = await state.get_data()
    link_code = data["link_code"]
    link_owner = data["link_owner"]

    db.save_message(sender_id=message.from_user.id, receiver_id=link_owner, link_code=link_code, message_text=message.text)

    owner_user = db.get_user(link_owner)
    is_premium = owner_user.get("is_premium", False) if owner_user else False

    if is_premium:
        sender_info = f"👤 @{message.from_user.username or 'username_yoq'}"

        if message.from_user.first_name:
            sender_info += f" ({message.from_user.first_name})"

    else:
        sender_info = "👤 Anonim foydalanuvchi"

    forward_text = f"📨 Sizga yangi anonim xabar bor!\n\n{sender_info}\n\n💬 Xabar:\n{message.text}"

    try:
        await message.bot.send_message(link_owner, forward_text, reply_markup=reply_keyboard(message.from_user.id))
        await message.answer("✅ Xabaringiz muvaffaqiyatli yuborildi!")

    except Exception:
        await message.answer("❌ Xabar yuborishda xatolik yuz berdi.")

    await state.clear()


@router.message(ReplyState.waiting_for_reply)
async def send_reply_to_user(message: types.Message, state: FSMContext):
    data = await state.get_data()
    sender_id = data["sender_id"]

    reply_text = f"📩 Admin sizga javob berdi:\n\n💬 {message.text}"

    try:
        await message.bot.send_message(sender_id, reply_text)
        await message.answer("✅ Javob foydalanuvchiga yuborildi!")
    except Exception:
        await message.answer("❌ Foydalanuvchiga javob yuborishda xatolik yuz berdi.")

    await state.clear()


@router.callback_query(lambda c: c.data.startswith("reply_"))
async def handle_reply_button(callback: types.CallbackQuery, state: FSMContext):
    sender_id = callback.data.split("_")[1]
    await state.update_data(sender_id=sender_id)
    await state.set_state(ReplyState.waiting_for_reply)
    await callback.message.answer("<b>✍️ Javobingizni yozing va men uni foydalanuvchiga yuboraman.</b>", parse_mode=ParseMode.HTML)
    await callback.answer()
