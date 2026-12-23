from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_all_books, get_book, add_book, get_progress, set_progress
from keyboards.inline import library_kb, reading_kb, cancel_kb, back_to_menu_kb, after_translate_kb
from utils.dictionary import lookup_word, format_lookup_result

router = Router()

class UploadBook(StatesGroup):
    waiting_for_file = State()
    waiting_for_title = State()

class TranslateWord(StatesGroup):
    waiting_for_word = State()

def split_into_paragraphs(text: str):
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(paragraphs) <= 1:
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    return paragraphs

@router.callback_query(F.data == "library")
async def show_library(callback: CallbackQuery):
    books = await get_all_books(callback.from_user.id)
    text = "📚 <b>Библиотека</b>\n\nВыбери книгу или загрузи свою:" if books else "Библиотека пуста."
    await callback.message.edit_text(text, reply_markup=library_kb(books))
    await callback.answer()

@router.callback_query(F.data.startswith("book_"))
async def open_book(callback: CallbackQuery):
    book_id = int(callback.data.split("_")[1])
    book = await get_book(book_id)
    if not book:
        await callback.answer("Книга не найдена", show_alert=True)
        return
    paragraphs = split_into_paragraphs(book["content"])
    current = await get_progress(callback.from_user.id, book_id)
    if current >= len(paragraphs):
        current = 0
        await set_progress(callback.from_user.id, book_id, 0)
    await send_paragraph(callback, book, paragraphs, current)
    await callback.answer()

async def send_paragraph(callback, book, paragraphs, index):
    total = len(paragraphs)
    header = f"📖 <b>{book['title']}</b>\n<i>{book.get('author') or ''}</i>\nАбзац {index+1} из {total}\n{'─'*20}\n\n"
    text = header + paragraphs[index]
    if len(text) > 4000:
        text = text[:4000] + "…"
    await callback.message.edit_text(text, reply_markup=reading_kb(book["id"], index < total-1, index > 0))

@router.callback_query(F.data.startswith("read_"))
async def navigate(callback: CallbackQuery):
    parts = callback.data.split("_")
    book_id, direction = int(parts[1]), parts[2]
    book = await get_book(book_id)
    if not book:
        return await callback.answer("Не найдено", show_alert=True)
    paragraphs = split_into_paragraphs(book["content"])
    current = await get_progress(callback.from_user.id, book_id)
    current = min(current + 1, len(paragraphs)-1) if direction == "next" else max(current - 1, 0)
    await set_progress(callback.from_user.id, book_id, current)
    await send_paragraph(callback, book, paragraphs, current)
    await callback.answer()

@router.callback_query(F.data.startswith("translate_"))
async def start_translate(callback: CallbackQuery, state: FSMContext):
    book_id = int(callback.data.split("_")[1])
    await state.set_state(TranslateWord.waiting_for_word)
    await state.update_data(book_id=book_id)
    await callback.message.answer("🔍 Напиши слово для перевода:", reply_markup=cancel_kb())
    await callback.answer()

@router.message(TranslateWord.waiting_for_word)
async def process_translate(message: Message, state: FSMContext):
    word = message.text.strip()
    data = await state.get_data()
    book_id = data.get("book_id")
    await message.answer("⏳ Ищу...")
    result = await lookup_word(word)
    await state.clear()
    await message.answer(format_lookup_result(result), reply_markup=after_translate_kb(book_id))

@router.callback_query(F.data == "upload_book")
async def start_upload(callback: CallbackQuery, state: FSMContext):
    await state.set_state(UploadBook.waiting_for_file)
    await callback.message.edit_text("📤 Отправь файл <b>.txt</b>", reply_markup=cancel_kb())
    await callback.answer()

@router.message(UploadBook.waiting_for_file, F.document)
async def process_file(message: Message, state: FSMContext, bot: Bot):
    doc = message.document
    if not doc.file_name.lower().endswith(".txt"):
        return await message.answer("Нужен файл .txt")
    if doc.file_size > 500000:
        return await message.answer("Файл слишком большой")
    file = await bot.get_file(doc.file_id)
    content = (await bot.download_file(file.file_path)).read().decode("utf-8", errors="ignore").strip()
    if len(content) < 50:
        return await message.answer("Текст слишком короткий")
    await state.update_data(content=content)
    await state.set_state(UploadBook.waiting_for_title)
    await message.answer("Напиши название книги:", reply_markup=cancel_kb())

@router.message(UploadBook.waiting_for_file)
async def wrong_file(message: Message):
    await message.answer("Отправь файл .txt")

@router.message(UploadBook.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if not (2 <= len(title) <= 100):
        return await message.answer("Название от 2 до 100 символов")
    data = await state.get_data()
    await add_book(title, message.from_user.first_name or "User", data["content"], message.from_user.id)
    await state.clear()
    await message.answer(f"✅ Книга «<b>{title}</b>» добавлена!", reply_markup=back_to_menu_kb())
