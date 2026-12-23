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
        f"Привет, <b>{user.first_name}</b>! 👋\n\n"
        "Бот для изучения английского через чтение.\n\n"
        "• Читай тексты абзацами\n"
        "• Переводи любые слова\n"
        "• Добавляй в словарь и практикуй\n"
        "• Уроки по темам и идиомы\n"
        "• Загружай свои тексты\n\n"
        "Выбирай:"
    )
    await message.answer(text, reply_markup=main_menu_kb())

@router.callback_query(F.data == "main_menu")
async def back_to_main(callback: CallbackQuery):
    await callback.message.edit_text("🏠 <b>Главное меню</b>", reply_markup=main_menu_kb())
    await callback.answer()
