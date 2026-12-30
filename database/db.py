import aiosqlite
from config import DB_PATH

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT)""")
        await db.execute("""CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, author TEXT, level TEXT DEFAULT 'A2', is_builtin INTEGER DEFAULT 0, owner_id INTEGER, content TEXT NOT NULL)""")
        await db.execute("""CREATE TABLE IF NOT EXISTS reading_progress (user_id INTEGER, book_id INTEGER, current_paragraph INTEGER DEFAULT 0, PRIMARY KEY (user_id, book_id))""")
        await db.execute("""CREATE TABLE IF NOT EXISTS vocabulary (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, word TEXT NOT NULL, translation TEXT, UNIQUE(user_id, word))""")
        
        await db.execute("""
    CREATE TABLE IF NOT EXISTS word_lists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

        await db.execute("""
    CREATE TABLE IF NOT EXISTS word_list_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        list_id INTEGER NOT NULL,
        word TEXT NOT NULL,
        translation TEXT,
        FOREIGN KEY (list_id) REFERENCES word_lists(id) ON DELETE CASCADE
    )
""")

        await db.commit()

async def add_user(user_id, username, full_name):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO users (user_id, username, full_name) VALUES (?, ?, ?)", (user_id, username, full_name))
        await db.commit()

async def get_all_books(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT id, title, author, level, is_builtin FROM books WHERE is_builtin = 1 OR owner_id = ? ORDER BY is_builtin DESC, title", (user_id,))
        return [dict(r) for r in await cursor.fetchall()]

async def get_book(book_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None

async def add_book(title, author, content, owner_id, level="A2"):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("INSERT INTO books (title, author, content, owner_id, is_builtin, level) VALUES (?, ?, ?, ?, 0, ?)", (title, author, content, owner_id, level))
        await db.commit()
        return cursor.lastrowid

async def get_progress(user_id, book_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT current_paragraph FROM reading_progress WHERE user_id = ? AND book_id = ?", (user_id, book_id))
        row = await cursor.fetchone()
        return row[0] if row else 0

async def set_progress(user_id, book_id, paragraph):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO reading_progress (user_id, book_id, current_paragraph) VALUES (?, ?, ?) ON CONFLICT(user_id, book_id) DO UPDATE SET current_paragraph = ?", (user_id, book_id, paragraph, paragraph))
        await db.commit()

async def add_word(user_id, word, translation=None):
    word = word.strip().lower()
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("INSERT INTO vocabulary (user_id, word, translation) VALUES (?, ?, ?)", (user_id, word, translation))
            await db.commit()
            return True
        except:
            return False

async def get_vocabulary(user_id, limit=40):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT word, translation FROM vocabulary WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
        return [dict(r) for r in await cursor.fetchall()]

async def get_random_words(user_id, count=5):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT word, translation FROM vocabulary WHERE user_id = ? ORDER BY RANDOM() LIMIT ?", (user_id, count))
        return [dict(r) for r in await cursor.fetchall()]

async def count_words(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM vocabulary WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        return row[0] if row else 0

async def create_word_list(user_id: int, title: str):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO word_lists (user_id, title) VALUES (?, ?)",
            (user_id, title)
        )
        await db.commit()
        return cursor.lastrowid

async def get_user_lists(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, title FROM word_lists WHERE user_id = ? ORDER BY id DESC",
            (user_id,)
        )
        return [dict(row) for row in await cursor.fetchall()]

async def get_list_words(list_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT word, translation FROM word_list_items WHERE list_id = ?",
            (list_id,)
        )
        return [dict(row) for row in await cursor.fetchall()]

async def add_words_to_list(list_id: int, words: list):
    async with aiosqlite.connect(DB_PATH) as db:
        for word, translation in words:
            await db.execute(
                "INSERT INTO word_list_items (list_id, word, translation) VALUES (?, ?, ?)",
                (list_id, word.lower().strip(), translation)
            )
        await db.commit()

async def delete_word_list(list_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM word_lists WHERE id = ? AND user_id = ?",
            (list_id, user_id)
        )
        await db.commit()

async def get_list_info(list_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, title FROM word_lists WHERE id = ? AND user_id = ?",
            (list_id, user_id)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

async def add_to_review(user_id: int, word: str, translation: str = None):
    """Добавляет слово в список 'На повторение'. Создаёт список, если его ещё нет."""
    async with aiosqlite.connect(DB_PATH) as db:
        # Ищем список "На повторение"
        cursor = await db.execute(
            "SELECT id FROM word_lists WHERE user_id = ? AND title = ?",
            (user_id, "На повторение")
        )
        row = await cursor.fetchone()
        
        if row:
            list_id = row[0]
        else:
            cursor = await db.execute(
                "INSERT INTO word_lists (user_id, title) VALUES (?, ?)",
                (user_id, "На повторение")
            )
            await db.commit()
            list_id = cursor.lastrowid

        # Добавляем слово, если его ещё нет в этом списке
        cursor = await db.execute(
            "SELECT id FROM word_list_items WHERE list_id = ? AND word = ?",
            (list_id, word.lower())
        )
        if not await cursor.fetchone():
            await db.execute(
                "INSERT INTO word_list_items (list_id, word, translation) VALUES (?, ?, ?)",
                (list_id, word.lower(), translation)
            )
            await db.commit()

async def remove_from_review(user_id: int, word: str):
    """Удаляет слово из списка 'На повторение'"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id FROM word_lists WHERE user_id = ? AND title = ?",
            (user_id, "На повторение")
        )
        row = await cursor.fetchone()
        if not row:
            return
        list_id = row[0]
        await db.execute(
            "DELETE FROM word_list_items WHERE list_id = ? AND word = ?",
            (list_id, word.lower())
        )
        await db.commit()
