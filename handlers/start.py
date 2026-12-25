from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from database.db import add_user
from keyboards.inline import main_menu_kb

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    await add_user(user.id, user.username, user.full_name)

    text = (
        f"👋 Привет, <b>{user.first_name}</b>!\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<b>English for Dentists</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Я помогу тебе подтянуть английский, особенно медицинский и стоматологический.\n\n"
        f"<b>Что умею:</b>\n"
        f"├ 📚 Читать тексты по абзацам\n"
        f"├ 🦷 Учить стоматологические термины\n"
        f"├ 🗣 Разбирать диалоги врача и пациента\n"
        f"├ 📖 Вести личный словарь\n"
        f"├ 🎯 Практиковать слова\n"
        f"└ 🔍 Быстро переводить любые слова\n\n"
        f"Выбирай раздел ниже 👇"
    )
    await message.answer(text, reply_markup=main_menu_kb())

@router.callback_query(F.data == "main_menu")
async def back_to_main(callback: CallbackQuery):
    text = (
        f"🏠 <b>Главное меню</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Выбери, чем хочешь заняться:"
    )
    await callback.message.edit_text(text, reply_markup=main_menu_kb())
    await callback.answer()
