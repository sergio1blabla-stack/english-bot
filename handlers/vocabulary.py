from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import add_word, get_vocabulary, count_words, get_random_words
from keyboards.inline import (
    back_to_menu_kb, practice_kb, cancel_kb, topics_kb, idioms_kb, dental_kb
)
from utils.dictionary import lookup_word, format_lookup_result
from utils.content import format_topic, format_idioms
import random

router = Router()

class AddWord(StatesGroup):
    waiting_for_word = State()

class DictSearch(StatesGroup):
    waiting_for_word = State()

# ========== СЛОВАРЬ ==========
@router.callback_query(F.data.startswith("addword_"))
async def start_add_word(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddWord.waiting_for_word)
    await callback.message.answer(
        "📝 Напиши слово.\nМожно сразу с переводом:\n<code>cavity — кариес</code>",
        reply_markup=cancel_kb()
    )
    await callback.answer()

@router.message(AddWord.waiting_for_word)
async def process_word(message: Message, state: FSMContext):
    text = message.text.strip()
    translation = None
    word = text
    for sep in ["—", "–", " - ", " — "]:
        if sep in text:
            parts = text.split(sep, 1)
            word, translation = parts[0].strip(), parts[1].strip()
            break
    success = await add_word(message.from_user.id, word, translation)
    await state.clear()
    msg = f"✅ <b>{word}</b>" + (f" — {translation}" if translation else "") + " добавлено!" if success else f"ℹ️ <b>{word}</b> уже есть в словаре."
    await message.answer(msg, reply_markup=back_to_menu_kb())

@router.callback_query(F.data == "vocabulary")
async def show_vocabulary(callback: CallbackQuery):
    words = await get_vocabulary(callback.from_user.id)
    total = await count_words(callback.from_user.id)
    if not words:
        text = "📖 <b>Словарь пока пуст</b>\n\nЧитай тексты и добавляй незнакомые слова."
    else:
        text = f"📖 <b>Мой словарь</b>\nВсего слов: <b>{total}</b>\n\n"
        for i, w in enumerate(words, 1):
            text += f"{i}. <b>{w['word']}</b>"
            if w.get("translation"):
                text += f" — {w['translation']}"
            text += "\n"
    await callback.message.edit_text(text, reply_markup=back_to_menu_kb())
    await callback.answer()

# ========== УЛУЧШЕННАЯ ПРАКТИКА ==========
@router.callback_query(F.data == "practice")
async def start_practice(callback: CallbackQuery):
    words = await get_random_words(callback.from_user.id, 1)
    if not words:
        await callback.message.edit_text(
            "🎯 <b>Практика</b>\n\nСначала добавь слова в словарь.\nЧитай тексты → нажимай «В словарь».",
            reply_markup=back_to_menu_kb()
        )
        return await callback.answer()

    w = words[0]
    translation = w.get("translation") or "—"

    # Красивая карточка
    text = (
        f"🎯 <b>Практика</b>\n"
        f"{'─' * 18}\n\n"
        f"<b>{w['word'].upper()}</b>\n\n"
        f"<tg-spoiler>{translation}</tg-spoiler>\n\n"
        f"<i>Нажми на чёрную полоску, чтобы увидеть перевод</i>"
    )
    await callback.message.edit_text(text, reply_markup=practice_kb())
    await callback.answer()

@router.callback_query(F.data == "practice_know")
async def practice_know(callback: CallbackQuery):
    await callback.answer("Отлично! Так держать 👍", show_alert=False)
    # Сразу даём следующее слово
    await start_practice(callback)

@router.callback_query(F.data == "stats")
async def show_stats(callback: CallbackQuery):
    total = await count_words(callback.from_user.id)
    await callback
