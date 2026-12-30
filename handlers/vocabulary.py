from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import (
    add_word, get_vocabulary, count_words, get_random_words,
    create_word_list, get_user_lists, get_list_words,
    add_words_to_list, delete_word_list, get_list_info
)
from keyboards.inline import (
    back_to_menu_kb, practice_kb, cancel_kb, topics_kb, idioms_kb, dental_kb,
    practice_menu_kb, my_lists_kb, list_actions_kb, literature_kb,
    practice_options_kb
)
from database.db import (
    add_word, get_vocabulary, count_words, get_random_words,
    create_word_list, get_user_lists, get_list_words,
    add_words_to_list, delete_word_list, get_list_info,
    add_to_review
)
import random

router = Router()

class AddWord(StatesGroup):
    waiting_for_word = State()

class DictSearch(StatesGroup):
    waiting_for_word = State()

class CreateList(StatesGroup):
    waiting_for_title = State()

class AddToList(StatesGroup):
    waiting_for_words = State()
    
@router.callback_query(F.data.startswith("addword_"))
async def start_add_word(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddWord.waiting_for_word)
    await callback.message.answer("📝 Напиши слово (можно: cavity — кариес):", reply_markup=cancel_kb())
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

    if not words:
        text = (
            "📖 <b>Мой словарь</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "Пока здесь пусто.\n\n"
            "Читай тексты и добавляй незнакомые слова —\n"
            "они будут появляться здесь."
        )
    else:
        text = (
            f"📖 <b>Мой словарь</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"Всего слов: <b>{total}</b>\n\n"
        )
        for i, w in enumerate(words, 1):
            text += f"{i}. <b>{w['word']}</b>"
            if w.get("translation"):
                text += f" — {w['translation']}"
            text += "\n"

    await callback.message.edit_text(text, reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "practice")
async def start_practice(callback: CallbackQuery):
    words = await get_random_words(callback.from_user.id, 5)
    if len(words) < 2:
        await callback.message.edit_text(
            "🎯 <b>Практика</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "Нужно хотя бы 2–3 слова в словаре.\n"
            "Добавь слова и возвращайся.",
            reply_markup=back_to_menu_kb()
        )
        return await callback.answer()

    correct = words[0]
    correct_translation = correct.get("translation") or "—"

    other_translations = [w.get("translation") or "—" for w in words[1:4]]
    options = other_translations + [correct_translation]
    random.shuffle(options)

    text = (
        f"🎯 <b>Практика</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Как переводится слово:\n\n"
        f"<b>{correct['word'].upper()}</b>\n\n"
        f"Выбери правильный вариант ↓"
    )

    from keyboards.inline import practice_options_kb
    await callback.message.edit_text(
        text,
        reply_markup=practice_options_kb(correct["word"], options)
    )
    await callback.answer()

@router.callback_query(F.data == "practice_ru")
async def start_practice_ru(callback: CallbackQuery, state: FSMContext):
    words = await get_random_words(callback.from_user.id, 5)
    # Берём только слова, у которых есть перевод
    words = [w for w in words if w.get("translation")]
    
    if len(words) < 2:
        await callback.message.edit_text(
            "🎯 <b>Практика 🇷🇺 → 🇬🇧</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "Нужно хотя бы 2–3 слова <b>с переводом</b> в словаре.",
            reply_markup=back_to_menu_kb()
        )
        return await callback.answer()

    import random
    random.shuffle(words)
    correct = words[0]
    
    # Теперь вопрос — русский перевод, варианты — английские слова
    question = correct["translation"]
    correct_answer = correct["word"]

    other = [w["word"] for w in words[1:4]]
    while len(other) < 3:
        other.append("—")

    options = other[:3] + [correct_answer]
    random.shuffle(options)

    await state.update_data(
        practice_list_id=0,
        practice_word=question,          # то, что показываем
        practice_correct=correct_answer, # правильный английский
        practice_options=options
    )

    text = (
        f"🎯 <b>Практика 🇷🇺 → 🇬🇧</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Как будет по-английски:\n\n"
        f"<b>{question.upper()}</b>\n\n"
        f"Выбери правильный вариант ↓"
    )

    await callback.message.edit_text(
        text,
        reply_markup=practice_options_kb(correct_answer, options, list_id=0)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("prac_"))
async def check_practice_answer(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    list_id = data.get("practice_list_id", 0)
    word = data.get("practice_word", "")
    correct = data.get("practice_correct", "—")
    options = data.get("practice_options", [])

    parts = callback.data.split("_")
    try:
        chosen_index = int(parts[-1])
        chosen = options[chosen_index] if chosen_index < len(options) else "—"
    except:
        chosen = "—"

    is_correct = chosen.lower() == str(correct).lower()

    if is_correct:
        result_text = f"✅ <b>Верно!</b>\n\n<b>{word}</b> — {correct}"
        try:
            # Удаляем оба варианта на всякий случай
            await remove_from_review(callback.from_user.id, str(word).lower())
            await remove_from_review(callback.from_user.id, str(correct).lower())
        except Exception:
            pass
    else:
        result_text = (
            f"❌ <b>Неверно</b>\n\n"
            f"Ты выбрал: {chosen}\n"
            f"Правильно: <b>{correct}</b>\n\n"
            f"📥 Слово добавлено в «На повторение»"
        )
        try:
            # Добавляем в обе стороны, чтобы потом точно нашлось
            await add_to_review(callback.from_user.id, str(word).lower(), str(correct))
            await add_to_review(callback.from_user.id, str(correct).lower(), str(word))
        except Exception:
            pass

    from keyboards.inline import practice_kb
    await callback.message.edit_text(
        result_text,
        reply_markup=practice_kb(list_id if list_id else None)
    )
    await callback.answer()

@router.callback_query(F.data == "stats")
async def show_stats(callback: CallbackQuery):
    total = await count_words(callback.from_user.id)
    await callback.message.edit_text(f"📊 Слов в словаре: <b>{total}</b>", reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "topics")
async def show_topics(callback: CallbackQuery):
    await callback.message.edit_text("🎓 <b>Уроки по темам</b>\n\nРаздел скоро будет наполнен.", reply_markup=topics_kb())
    await callback.answer()

@router.callback_query(F.data.startswith("topic_"))
async def show_topic(callback: CallbackQuery):
    await callback.answer("Скоро!", show_alert=True)

@router.callback_query(F.data == "idioms")
async def show_idioms_menu(callback: CallbackQuery):
    await callback.message.edit_text("💬 <b>Устойчивые выражения</b>\n\nРаздел скоро будет наполнен.", reply_markup=idioms_kb())
    await callback.answer()

@router.callback_query(F.data.startswith("idiom_"))
async def show_idiom(callback: CallbackQuery):
    await callback.answer("Скоро!", show_alert=True)

# ========== СТОМАТОЛОГИЯ ==========

DENTAL_TERMS = {
    "basic": {
        "title": "🦷 Основные термины",
        "items": [
            ("tooth", "зуб"),
            ("teeth", "зубы"),
            ("gum", "десна"),
            ("gums", "дёсны"),
            ("cavity", "кариес / дупло"),
            ("filling", "пломба"),
            ("crown", "коронка"),
            ("root canal", "лечение каналов"),
            ("extraction", "удаление зуба"),
            ("plaque", "зубной налёт"),
            ("tartar", "зубной камень"),
            ("toothache", "зубная боль"),
            ("sensitive teeth", "чувствительные зубы"),
            ("wisdom tooth", "зуб мудрости"),
            ("brace / braces", "брекеты"),
            ("implant", "имплант"),
            ("denture", "протез"),
            ("floss", "зубная нить"),
            ("mouthwash", "ополаскиватель"),
            ("numb", "онеметь / обезболить"),
        ]
    }
}

DENTAL_DIALOGS = {
    "checkup": {
        "title": "🗣 Диалог: Осмотр",
        "text": (
            "<b>Patient:</b> Good morning, doctor.\n"
            "<b>Dentist:</b> Good morning. What seems to be the problem?\n\n"
            "<b>Patient:</b> I have a toothache on the upper left side.\n"
            "<b>Dentist:</b> How long have you had this pain?\n\n"
            "<b>Patient:</b> For about three days. It hurts when I drink something cold.\n"
            "<b>Dentist:</b> I see. Let me take a look. Please open your mouth wide.\n\n"
            "<b>Dentist:</b> You have a small cavity. We need to put a filling.\n"
            "<b>Patient:</b> Will it hurt?\n"
            "<b>Dentist:</b> I’ll give you a local anaesthetic. You won’t feel any pain."
        )
    },
    "cleaning": {
        "title": "🗣 Диалог: Чистка",
        "text": (
            "<b>Dentist:</b> Today we’re going to do a professional cleaning.\n"
            "<b>Patient:</b> Okay. Do I need an injection?\n\n"
            "<b>Dentist:</b> No, not for cleaning. I’ll just remove the plaque and tartar.\n"
            "<b>Patient:</b> My gums sometimes bleed when I brush.\n\n"
            "<b>Dentist:</b> That’s quite common. You should floss every day and use a soft toothbrush.\n"
            "<b>Patient:</b> How often should I come for a cleaning?\n"
            "<b>Dentist:</b> Every six months is usually enough."
        )
    }
}

DENTAL_PROCEDURES = {
    "title": "📋 Частые процедуры",
    "items": [
        ("Check-up / Examination", "Осмотр"),
        ("Dental cleaning / Scaling", "Профессиональная чистка"),
        ("Filling", "Пломбирование"),
        ("Root canal treatment", "Лечение корневых каналов"),
        ("Tooth extraction", "Удаление зуба"),
        ("Crown placement", "Установка коронки"),
        ("Dental implant", "Установка импланта"),
        ("Teeth whitening", "Отбеливание"),
        ("Braces adjustment", "Коррекция брекетов"),
        ("X-ray", "Рентген"),
    ]
}

@router.callback_query(F.data == "dental")
async def show_dental(callback: CallbackQuery):
    text = (
        "🦷 <b>Стоматологический английский</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Здесь собраны самые нужные материалы\n"
        "для работы и учёбы:\n\n"
        "• Основные термины\n"
        "• Диалоги врача и пациента\n"
        "• Названия процедур\n\n"
        "Выбирай раздел:"
    )
    await callback.message.edit_text(text, reply_markup=dental_kb())
    await callback.answer()

@router.callback_query(F.data == "dental_terms")
async def show_dental_terms(callback: CallbackQuery):
    data = DENTAL_TERMS["basic"]
    text = f"<b>{data['title']}</b>\n\n"
    for eng, rus in data["items"]:
        text += f"• <b>{eng}</b> — {rus}\n"
    text += "\n<i>Добавляй нужные слова в свой словарь</i>"
    await callback.message.edit_text(text, reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "dental_dialogs")
async def show_dental_dialogs(callback: CallbackQuery):
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from aiogram.types import InlineKeyboardButton
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="Осмотр (Check-up)", callback_data="dialog_checkup"))
    b.row(InlineKeyboardButton(text="Чистка (Cleaning)", callback_data="dialog_cleaning"))
    b.row(InlineKeyboardButton(text="◀️ Назад", callback_data="dental"))
    await callback.message.edit_text("🗣 <b>Диалоги врач – пациент</b>\n\nВыбери диалог:", reply_markup=b.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("dialog_"))
async def show_dialog(callback: CallbackQuery):
    key = callback.data.replace("dialog_", "")
    data = DENTAL_DIALOGS.get(key)
    if not data:
        await callback.answer("Не найдено")
        return
    await callback.message.edit_text(
        f"<b>{data['title']}</b>\n\n{data['text']}",
        reply_markup=back_to_menu_kb()
    )
    await callback.answer()

@router.callback_query(F.data == "dental_procedures")
async def show_dental_procedures(callback: CallbackQuery):
    data = DENTAL_PROCEDURES
    text = f"<b>{data['title']}</b>\n\n"
    for eng, rus in data["items"]:
        text += f"• <b>{eng}</b> — {rus}\n"
    await callback.message.edit_text(text, reply_markup=back_to_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "dict_search")
async def start_dict(callback: CallbackQuery, state: FSMContext):
    await state.set_state(DictSearch.waiting_for_word)
    await callback.message.edit_text("🔍 Напиши английское слово:", reply_markup=cancel_kb())
    await callback.answer()

@router.message(DictSearch.waiting_for_word)
async def process_dict(message: Message, state: FSMContext):
    from utils.dictionary import lookup_word, format_lookup_result
    await message.answer("⏳ Ищу...")
    result = await lookup_word(message.text.strip())
    await state.clear()
    await message.answer(format_lookup_result(result), reply_markup=back_to_menu_kb())

# ========== РЕКОМЕНДУЕМАЯ ЛИТЕРАТУРА ==========

from keyboards.inline import literature_kb

LITERATURE = {
    "a2": {
        "title": "📗 A2 — Начальный+",
        "items": [
            ("English File Elementary", "Один из лучших учебников для начинающих. Много практики говорения."),
            ("Oxford Bookworms (Stage 1–2)", "Упрощённые рассказы. Очень удобно читать."),
            ("Penguin Readers (Easy Starts / Level 1–2)", "Короткие адаптированные книги."),
        ]
    },
    "b1": {
        "title": "📘 B1 — Средний",
        "items": [
            ("English File Pre-Intermediate / Intermediate", "Отличный баланс грамматики и разговорной практики."),
            ("Oxford Bookworms (Stage 3–4)", "Более сложные истории, хороший словарный запас."),
            ("Short Stories by O. Henry", "Классика + уже есть один рассказ в боте."),
        ]
    },
    "b2": {
        "title": "📙 B2+ — Выше среднего",
        "items": [
            ("English File Upper-Intermediate", "Для тех, кто хочет уверенно говорить."),
            ("Authentic medical articles", "Настоящие статьи — лучшая практика для профессионалов."),
            ("Graded Readers Stage 5–6", "Почти оригинальный язык."),
        ]
    },
    "dental": {
        "title": "🦷 Медицина & Стоматология",
        "items": [
            ("Professional English in Use: Medicine", "Один из лучших учебников медицинского английского."),
            ("English for Dental Professionals", "Специально для стоматологов (термины + диалоги)."),
            ("Check Your English Vocabulary for Medicine", "Отличная книга для расширения словаря."),
            ("Oxford English for Careers: Dentistry", "Учебник с фокусом на стоматологию (если найдёте)."),
        ]
    },
    "free": {
        "title": "📖 Бесплатно прямо в боте",
        "items": [
            ("The Lost Key", "Простой рассказ (A2) — уже в Библиотеке."),
            ("A Day in London", "Лёгкий текст про Лондон (A2)."),
            ("The Gift of the Magi", "Классический рассказ O. Henry (B1)."),
        ]
    }
}

@router.callback_query(F.data == "literature")
async def show_literature(callback: CallbackQuery):
    text = (
        "📚 <b>Рекомендуемая литература</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Подборка полезных материалов\n"
        "по уровням и направлениям.\n\n"
        "Выбери категорию:"
    )
    await callback.message.edit_text(text, reply_markup=literature_kb())
    await callback.answer()

@router.callback_query(F.data.startswith("lit_"))
async def show_literature_category(callback: CallbackQuery):
    key = callback.data.replace("lit_", "")
    data = LITERATURE.get(key)
    if not data:
        await callback.answer("Не найдено")
        return

    text = f"<b>{data['title']}</b>\n\n"
    for title, desc in data["items"]:
        text += f"• <b>{title}</b>\n  <i>{desc}</i>\n\n"

    text += "────────────────\n"
    text += "Книги из раздела «Бесплатно в боте» можно читать прямо здесь в Библиотеке."

    await callback.message.edit_text(text, reply_markup=literature_kb())
    await callback.answer()

# ========== МОИ СПИСКИ ДЛЯ ПРАКТИКИ ==========

@router.callback_query(F.data == "practice_menu")
async def practice_menu(callback: CallbackQuery):
    text = (
        "🎯 <b>Практика</b>\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "Выбери режим:"
    )
    await callback.message.edit_text(text, reply_markup=practice_menu_kb())
    await callback.answer()

@router.callback_query(F.data == "my_lists")
async def show_my_lists(callback: CallbackQuery):
    lists = await get_user_lists(callback.from_user.id)
    if not lists:
        text = (
            "📋 <b>Мои списки</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "У тебя пока нет списков.\n"
            "Создай первый — например «К зачёту»."
        )
    else:
        text = (
            "📋 <b>Мои списки</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "Выбери список:"
        )
    await callback.message.edit_text(text, reply_markup=my_lists_kb(lists))
    await callback.answer()

@router.callback_query(F.data == "create_list")
async def start_create_list(callback: CallbackQuery, state: FSMContext):
    await state.set_state(CreateList.waiting_for_title)
    await callback.message.edit_text(
        "📝 Напиши название списка:\n\n"
        "Например: <code>К зачёту 26.12</code> или <code>Unit 5</code>",
        reply_markup=cancel_kb()
    )
    await callback.answer()

@router.message(CreateList.waiting_for_title)
async def process_list_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if not (2 <= len(title) <= 50):
        await message.answer("Название должно быть от 2 до 50 символов.")
        return
    list_id = await create_word_list(message.from_user.id, title)
    await state.clear()
    await message.answer(
        f"✅ Список <b>«{title}»</b> создан!\n\n"
        f"Теперь можешь добавить в него слова.",
        reply_markup=list_actions_kb(list_id)
    )

@router.callback_query(F.data.startswith("list_"))
async def open_list(callback: CallbackQuery):
    list_id = int(callback.data.split("_")[1])
    info = await get_list_info(list_id, callback.from_user.id)
    if not info:
        await callback.answer("Список не найден", show_alert=True)
        return

    words = await get_list_words(list_id)
    text = (
        f"📄 <b>{info['title']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"Слов в списке: <b>{len(words)}</b>\n\n"
    )
    if words:
        for i, w in enumerate(words[:15], 1):
            text += f"{i}. {w['word']}"
            if w.get("translation"):
                text += f" — {w['translation']}"
            text += "\n"
        if len(words) > 15:
            text += f"\n... и ещё {len(words) - 15}"
    else:
        text += "Список пока пустой."

    # Разные кнопки в зависимости от названия списка
    if info["title"] == "На повторение":
        from keyboards.inline import InlineKeyboardBuilder, InlineKeyboardButton
        b = InlineKeyboardBuilder()
        b.row(InlineKeyboardButton(text="🎯  Практика (смешанная)", callback_data=f"plistmix_{list_id}"))
        b.row(InlineKeyboardButton(text="➕  Добавить слова", callback_data=f"add_to_list_{list_id}"))
        b.row(InlineKeyboardButton(text="🗑  Удалить список", callback_data=f"delete_list_{list_id}"))
        b.row(InlineKeyboardButton(text="◀️  К спискам", callback_data="my_lists"))
        kb = b.as_markup()
    else:
        kb = list_actions_kb(list_id)

    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()

@router.callback_query(F.data.startswith("add_to_list_"))
async def start_add_to_list(callback: CallbackQuery, state: FSMContext):
    list_id = int(callback.data.split("_")[3])
    await state.set_state(AddToList.waiting_for_words)
    await state.update_data(list_id=list_id)
    await callback.message.edit_text(
        "➕ <b>Добавление слов</b>\n\n"
        "Отправь слова одним сообщением.\n"
        "Можно по одному или сразу списком:\n\n"
        "<code>cavity — кариес\n"
        "filling — пломба\n"
        "gum — десна</code>\n\n"
        "Формат: слово — перевод (перевод необязателен)",
        reply_markup=cancel_kb()
    )
    await callback.answer()

@router.message(AddToList.waiting_for_words)
async def process_add_to_list(message: Message, state: FSMContext):
    data = await state.get_data()
    list_id = data["list_id"]
    lines = message.text.strip().splitlines()
    words_to_add = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        translation = None
        word = line
        for sep in ["—", "–", " - ", " — "]:
            if sep in line:
                parts = line.split(sep, 1)
                word = parts[0].strip()
                translation = parts[1].strip()
                break
        if word:
            words_to_add.append((word, translation))
    if not words_to_add:
        await message.answer("Не удалось распознать слова. Попробуй ещё раз.")
        return
    await add_words_to_list(list_id, words_to_add)
    await state.clear()
    await message.answer(
        f"✅ Добавлено слов: <b>{len(words_to_add)}</b>",
        reply_markup=list_actions_kb(list_id)
    )

@router.callback_query(F.data.startswith("delete_list_"))
async def delete_list(callback: CallbackQuery):
    list_id = int(callback.data.split("_")[2])
    await delete_word_list(list_id, callback.from_user.id)
    await callback.answer("Список удалён", show_alert=True)
    lists = await get_user_lists(callback.from_user.id)
    text = "📋 <b>Мои списки</b>\n━━━━━━━━━━━━━━━━━━\n\nВыбери список:" if lists else "📋 Списков больше нет."
    await callback.message.edit_text(text, reply_markup=my_lists_kb(lists))

@router.callback_query(F.data.startswith("plist_"))
async def practice_from_list(callback: CallbackQuery, state: FSMContext):
    list_id = int(callback.data.replace("plist_", ""))
    words = await get_list_words(list_id)
    if len(words) < 2:
        await callback.answer("В списке должно быть хотя бы 2 слова", show_alert=True)
        return

    import random
    random.shuffle(words)
    correct = words[0]
    correct_translation = correct.get("translation") or "—"

    other = []
    for w in words[1:]:
        t = w.get("translation")
        if t and t != correct_translation and t not in other:
            other.append(t)
        if len(other) >= 3:
            break
    while len(other) < 3:
        other.append("—")

    options = other[:3] + [correct_translation]
    random.shuffle(options)

    await state.update_data(
        practice_list_id=list_id,
        practice_word=correct["word"],
        practice_correct=correct_translation,
        practice_options=options
    )

    text = (
        f"🎯 <b>Практика по списку</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Как переводится:\n\n"
        f"<b>{correct['word'].upper()}</b>\n\n"
        f"Выбери правильный вариант ↓"
    )

    await callback.message.edit_text(
        text,
        reply_markup=practice_options_kb(correct["word"], options, list_id=list_id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("plistru_"))
async def practice_from_list_ru(callback: CallbackQuery, state: FSMContext):
    try:
        list_id = int(callback.data.replace("plistru_", ""))
        words = await get_list_words(list_id)
        words = [w for w in words if w.get("translation")]

        if len(words) < 2:
            await callback.answer("Нужно хотя бы 2 слова с переводом", show_alert=True)
            return

        import random
        random.shuffle(words)
        correct = words[0]

        question = correct.get("translation") or "—"
        correct_answer = correct.get("word") or "—"

        other = []
        for w in words[1:]:
            w_word = w.get("word")
            if w_word and w_word != correct_answer:
                other.append(w_word)
            if len(other) >= 3:
                break
        while len(other) < 3:
            other.append("—")

        options = other[:3] + [correct_answer]
        random.shuffle(options)

        await state.update_data(
            practice_list_id=list_id,
            practice_word=question,
            practice_correct=correct_answer,
            practice_options=options
        )

        text = (
            f"🎯 <b>Практика 🇷🇺 → 🇬🇧</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"Как будет по-английски:\n\n"
            f"<b>{question}</b>\n\n"
            f"Выбери вариант ↓"
        )

        kb = practice_options_kb(correct_answer, options, list_id=list_id)
        await callback.message.edit_text(text, reply_markup=kb)
        await callback.answer()

    except Exception as e:
        await callback.message.answer(f"Ошибка: {e}")
        await callback.answer()

@router.callback_query(F.data.startswith("plistmix_"))
async def practice_mixed(callback: CallbackQuery, state: FSMContext):
    list_id = int(callback.data.replace("plistmix_", ""))
    words = await get_list_words(list_id)
    words = [w for w in words if w.get("word") and w.get("translation")]

    if len(words) < 2:
        await callback.answer("Нужно хотя бы 2 слова с переводом", show_alert=True)
        return

    import random
    random.shuffle(words)
    correct = words[0]

    # Случайно выбираем направление
    direction = random.choice(["en_ru", "ru_en"])

    if direction == "en_ru":
        question = correct["word"]
        correct_answer = correct["translation"]
        other = [w["translation"] for w in words[1:] if w.get("translation") and w["translation"] != correct_answer]
    else:
        question = correct["translation"]
        correct_answer = correct["word"]
        other = [w["word"] for w in words[1:] if w.get("word") and w["word"] != correct_answer]

    other = other[:3]
    while len(other) < 3:
        other.append("—")

    options = other + [correct_answer]
    random.shuffle(options)

    await state.update_data(
        practice_list_id=list_id,
        practice_word=question,
        practice_correct=correct_answer,
        practice_options=options
    )

    direction_text = "🇬🇧 → 🇷🇺" if direction == "en_ru" else "🇷🇺 → 🇬🇧"

    text = (
        f"🎯 <b>Практика (смешанная)</b> {direction_text}\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>{question.upper()}</b>\n\n"
        f"Выбери правильный вариант ↓"
    )

    await callback.message.edit_text(
        text,
        reply_markup=practice_options_kb(correct_answer, options, list_id=list_id)
    )
    await callback.answer()
