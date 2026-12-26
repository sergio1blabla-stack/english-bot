from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📚  Библиотека", callback_data="library"))
    b.row(
        InlineKeyboardButton(text="🦷  Стоматология", callback_data="dental"),
        InlineKeyboardButton(text="🎓  Темы", callback_data="topics")
    )
    b.row(
        InlineKeyboardButton(text="💬  Идиомы", callback_data="idioms"),
        InlineKeyboardButton(text="📖  Словарь", callback_data="vocabulary")
    )
    b.row(
        InlineKeyboardButton(text="🎯  Практика", callback_data="practice_menu"),
        InlineKeyboardButton(text="🔍  Перевод", callback_data="dict_search")
    )
    b.row(InlineKeyboardButton(text="📚  Рекомендую", callback_data="literature"))
    b.row(InlineKeyboardButton(text="📊  Прогресс", callback_data="stats"))
    return b.as_markup()

def library_kb(books):
    b = InlineKeyboardBuilder()
    for book in books:
        prefix = "📗" if book["is_builtin"] else "📘"
        title = f"{prefix} {book['title']}"
        if book.get("level"):
            title += f"  ·  {book['level']}"
        b.row(InlineKeyboardButton(text=title[:58], callback_data=f"book_{book['id']}"))
    b.row(InlineKeyboardButton(text="➕  Загрузить свой текст", callback_data="upload_book"))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="main_menu"))
    return b.as_markup()

def reading_kb(book_id, has_next, has_prev):
    b = InlineKeyboardBuilder()
    nav = []
    if has_prev:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"read_{book_id}_prev"))
    if has_next:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"read_{book_id}_next"))
    if nav:
        b.row(*nav)
    b.row(
        InlineKeyboardButton(text="🔍  Перевести", callback_data=f"translate_{book_id}"),
        InlineKeyboardButton(text="➕  В словарь", callback_data=f"addword_{book_id}")
    )
    b.row(
        InlineKeyboardButton(text="📚  Библиотека", callback_data="library"),
        InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu")
    )
    return b.as_markup()

def back_to_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🏠  Главное меню", callback_data="main_menu"))
    return b.as_markup()

def cancel_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="❌  Отмена", callback_data="main_menu"))
    return b.as_markup()

def practice_kb(list_id=None):
    b = InlineKeyboardBuilder()
    if list_id:
        b.row(InlineKeyboardButton(text="🔄  Следующее слово", callback_data=f"practice_list_{list_id}"))
    else:
        b.row(InlineKeyboardButton(text="🔄  Следующее слово", callback_data="practice"))
    b.row(InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu"))
    return b.as_markup()

def practice_options_kb(correct_word, options, list_id=None):
    b = InlineKeyboardBuilder()
    for i, opt in enumerate(options):
        # Короткий callback: prac_{list_id}_{word}_{index}
        lid = list_id if list_id else 0
        cb = f"prac_{lid}_{correct_word}_{i}"
        # Обрезаем, если вдруг слишком длинно
        if len(cb) > 60:
            cb = f"prac_{lid}_{i}"
        b.row(InlineKeyboardButton(text=opt[:40], callback_data=cb))
    b.row(InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu"))
    return b.as_markup()

def practice_choice_kb(word_id, options):
    """Кнопки с вариантами ответа"""
    b = InlineKeyboardBuilder()
    for opt in options:
        b.row(InlineKeyboardButton(text=opt, callback_data=f"prac_{word_id}_{opt}"))
    b.row(InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu"))
    return b.as_markup()

def after_translate_kb(book_id=None):
    b = InlineKeyboardBuilder()
    if book_id:
        b.row(InlineKeyboardButton(text="➕  В словарь", callback_data=f"addword_{book_id}"))
        b.row(InlineKeyboardButton(text="◀️  К тексту", callback_data=f"book_{book_id}"))
    b.row(InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu"))
    return b.as_markup()

def topics_kb():
    b = InlineKeyboardBuilder()
    topics = [
        ("✈️  Travel", "topic_travel"),
        ("🍔  Food", "topic_food"),
        ("💼  Work", "topic_work"),
        ("😊  Emotions", "topic_emotions"),
        ("🏠  Home", "topic_home"),
        ("👥  People", "topic_people"),
    ]
    for text, data in topics:
        b.row(InlineKeyboardButton(text=text, callback_data=data))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="main_menu"))
    return b.as_markup()

def idioms_kb():
    b = InlineKeyboardBuilder()
    cats = [
        ("🔥  Каждый день", "idiom_daily"),
        ("💼  Работа", "idiom_work"),
        ("😄  Эмоции", "idiom_emotions"),
        ("💬  Разговорные", "idiom_spoken"),
    ]
    for text, data in cats:
        b.row(InlineKeyboardButton(text=text, callback_data=data))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="main_menu"))
    return b.as_markup()

def dental_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🦷  Основные термины", callback_data="dental_terms"))
    b.row(InlineKeyboardButton(text="🗣  Диалоги врач–пациент", callback_data="dental_dialogs"))
    b.row(InlineKeyboardButton(text="📋  Процедуры", callback_data="dental_procedures"))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="main_menu"))
    return b.as_markup()

def literature_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📗  A2 — Начальный+", callback_data="lit_a2"))
    b.row(InlineKeyboardButton(text="📘  B1 — Средний", callback_data="lit_b1"))
    b.row(InlineKeyboardButton(text="📙  B2+ — Выше среднего", callback_data="lit_b2"))
    b.row(InlineKeyboardButton(text="🦷  Медицина & Стоматология", callback_data="lit_dental"))
    b.row(InlineKeyboardButton(text="📖  Бесплатно в боте", callback_data="lit_free"))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="main_menu"))
    return b.as_markup()

def practice_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🇬🇧 → 🇷🇺  Английский → Русский", callback_data="practice"))
    b.row(InlineKeyboardButton(text="🇷🇺 → 🇬🇧  Русский → Английский", callback_data="practice_ru"))
    b.row(InlineKeyboardButton(text="📋  Мои списки", callback_data="my_lists"))
    b.row(InlineKeyboardButton(text="🏠  Меню", callback_data="main_menu"))
    return b.as_markup()

def my_lists_kb(lists):
    b = InlineKeyboardBuilder()
    for lst in lists:
        b.row(InlineKeyboardButton(
            text=f"📄 {lst['title']}",
            callback_data=f"list_{lst['id']}"
        ))
    b.row(InlineKeyboardButton(text="➕  Создать список", callback_data="create_list"))
    b.row(InlineKeyboardButton(text="◀️  Назад", callback_data="practice_menu"))
    return b.as_markup()

def list_actions_kb(list_id):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🇬🇧 → 🇷🇺  Практика", callback_data=f"practice_list_{list_id}"))
    b.row(InlineKeyboardButton(text="🇷🇺 → 🇬🇧  Практика", callback_data=f"practice_list_ru_{list_id}"))
    b.row(InlineKeyboardButton(text="➕  Добавить слова", callback_data=f"add_to_list_{list_id}"))
    b.row(InlineKeyboardButton(text="🗑  Удалить список", callback_data=f"delete_list_{list_id}"))
    b.row(InlineKeyboardButton(text="◀️  К спискам", callback_data="my_lists"))
    return b.as_markup()
