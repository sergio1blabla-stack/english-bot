from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import add_word, get_vocabulary, count_words, get_random_words
from keyboards.inline import back_to_menu_kb, practice_kb, cancel_kb, topics_kb, idioms_kb
from utils.dictionary import lookup_word, format_lookup_result
from utils.content import format_topic, format_idioms

router = Router()

class AddWord(StatesGroup):
    waiting_for_word = State()

class DictSearch(StatesGroup):
    waiting_for_word = State()

@router.callback_query(F.data.startswith("addword_"))
async def start_add_word(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddWord.waiting_for_word)
    await callback.message.answer("📝 Напиши слово (можно: apple — яблоко):", reply_markup=cancel_kb())
    await callback.answer()

@router.message(AddWord.waiting_for_word)
async def process_word(message: Message, state: FSMContext):
    text = message.text.strip()
    translation = None
    word = text
    for sep in ["—", "–", " - "]:
        if sep in text:
            parts = text.split(sep, 1)
            word, translation = parts[0].strip(), parts[1].strip()
            break
    success = await add_word(message.from_user.id, word, translation)
    await state.clear()
    msg = f"✅ <b>{word}</b> добавлено!" if success else f"ℹ️ <b>{word}</b> уже есть."
    await message.answer(msg, reply_markup=back_to_menu_kb())

@router.callback_query(F.data == "vocabulary")
async def show_vocabulary(callback: CallbackQuery):
    words = await get_vocabulary(callback.from_user.id)
    total = await count_words(callback.from_user.id)
    text = "📖 Словарь пуст." if not words else f"📖 <b>Словарь</b> ({total})\n\n" + "\n".join([f"• <b>{w['word']}</b>" + (f" — {w['translation']}" if w.get('translation') else "") for w in words])
    await callback.message.edit_text(text, reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "practice")
async def start_practice(callback: CallbackQuery):
    words = await get_random_words(callback.from_user.id, 5)
    if not words:
        await callback.message.edit_text("🎯 Сначала добавь слова.", reply_markup=back_to_menu_kb())
        return await callback.answer()
    text = "🎯 <b>Практика</b>\n\n" + "\n".join([f"{i}. <b>{w['word']}</b>\n   <tg-spoiler>{w.get('translation') or '—'}</tg-spoiler>" for i, w in enumerate(words, 1)])
    await callback.message.edit_text(text, reply_markup=practice_kb())
    await callback.answer()

@router.callback_query(F.data == "stats")
async def show_stats(callback: CallbackQuery):
    total = await count_words(callback.from_user.id)
    await callback.message.edit_text(f"📊 Слов в словаре: <b>{total}</b>", reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "topics")
async def show_topics(callback: CallbackQuery):
    await callback.message.edit_text("🎓 <b>Уроки по темам</b>", reply_markup=topics_kb())
    await callback.answer()

@router.callback_query(F.data.startswith("topic_"))
async def show_topic(callback: CallbackQuery):
    await callback.message.edit_text(format_topic(callback.data.replace("topic_", "")), reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "idioms")
async def show_idioms_menu(callback: CallbackQuery):
    await callback.message.edit_text("💬 <b>Устойчивые выражения</b>", reply_markup=idioms_kb())
    await callback.answer()

@router.callback_query(F.data.startswith("idiom_"))
async def show_idiom(callback: CallbackQuery):
    await callback.message.edit_text(format_idioms(callback.data.replace("idiom_", "")), reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "dict_search")
async def start_dict(callback: CallbackQuery, state: FSMContext):
    await state.set_state(DictSearch.waiting_for_word)
    await callback.message.edit_text("🔍 Напиши английское слово:", reply_markup=cancel_kb())
    await callback.answer()

@router.message(DictSearch.waiting_for_word)
async def process_dict(message: Message, state: FSMContext):
    await message.answer("⏳ Ищу...")
    result = await lookup_word(message.text.strip())
    await state.clear()
    await message.answer(format_lookup_result(result), reply_markup=back_to_menu_kb())
