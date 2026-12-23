from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📚 Библиотека", callback_data="library"))
    b.row(InlineKeyboardButton(text="🎓 Уроки по темам", callback_data="topics"),
          InlineKeyboardButton(text="💬 Устойчивые выражения", callback_data="idioms"))
    b.row(InlineKeyboardButton(text="📖 Мой словарь", callback_data="vocabulary"),
          InlineKeyboardButton(text="🎯 Практика", callback_data="practice"))
    b.row(InlineKeyboardButton(text="🔍 Словарь", callback_data="dict_search"),
          InlineKeyboardButton(text="📊 Статистика", callback_data="stats"))
    return b.as_markup()

def library_kb(books):
    b = InlineKeyboardBuilder()
    for book in books:
        prefix = "📗" if book["is_builtin"] else "📘"
        title = f"{prefix} {book['title']}"
        if book.get("level"):
            title += f" [{book['level']}]"
        b.row(InlineKeyboardButton(text=title[:60], callback_data=f"book_{book['id']}"))
    b.row(InlineKeyboardButton(text="➕ Загрузить свой текст", callback_data="upload_book"))
    b.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu"))
    return b.as_markup()

def reading_kb(book_id, has_next, has_prev):
    b = InlineKeyboardBuilder()
    nav = []
    if has_prev:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"read_{book_id}_prev"))
    if has_next:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"read_{book_id}_next"))
    if nav:
        b.row(*nav)
    b.row(InlineKeyboardButton(text="🔍 Перевести слово", callback_data=f"translate_{book_id}"),
          InlineKeyboardButton(text="📝 В словарь", callback_data=f"addword_{book_id}"))
    b.row(InlineKeyboardButton(text="📚 Библиотека", callback_data="library"),
          InlineKeyboardButton(text="🏠 Меню", callback_data="main_menu"))
    return b.as_markup()

def back_to_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu"))
    return b.as_markup()

def cancel_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="❌ Отмена", callback_data="main_menu"))
    return b.as_markup()

def practice_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🔄 Ещё", callback_data="practice"))
    b.row(InlineKeyboardButton(text="🏠 Меню", callback_data="main_menu"))
    return b.as_markup()

def after_translate_kb(book_id=None):
    b = InlineKeyboardBuilder()
    if book_id:
        b.row(InlineKeyboardButton(text="📝 Добавить в словарь", callback_data=f"addword_{book_id}"))
        b.row(InlineKeyboardButton(text="⬅️ К тексту", callback_data=f"book_{book_id}"))
    b.row(InlineKeyboardButton(text="🏠 Меню", callback_data="main_menu"))
    return b.as_markup()

def topics_kb():
    b = InlineKeyboardBuilder()
    topics = [("✈️ Travel", "topic_travel"), ("🍔 Food", "topic_food"), ("💼 Work", "topic_work"),
              ("😊 Emotions", "topic_emotions"), ("🏠 Home", "topic_home"), ("👥 People", "topic_people")]
    for text, data in topics:
        b.row(InlineKeyboardButton(text=text, callback_data=data))
    b.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu"))
    return b.as_markup()

def idioms_kb():
    b = InlineKeyboardBuilder()
    cats = [("🔥 Каждый день", "idiom_daily"), ("💼 Работа", "idiom_work"),
            ("😄 Эмоции", "idiom_emotions"), ("💬 Разговорные", "idiom_spoken")]
    for text, data in cats:
        b.row(InlineKeyboardButton(text=text, callback_data=data))
    b.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu"))
    return b.as_markup()
