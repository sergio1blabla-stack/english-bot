import os
import aiosqlite
from config import DB_PATH

async def load_builtin_books():
    texts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "texts")
    books = [
        {"filename": "the_lost_key.txt", "title": "The Lost Key", "author": "English Bot", "level": "A2"},
        {"filename": "a_day_in_london.txt", "title": "A Day in London", "author": "English Bot", "level": "A2"},
        {"filename": "the_gift_of_the_magi.txt", "title": "The Gift of the Magi", "author": "O. Henry", "level": "B1"},
    ]
    async with aiosqlite.connect(DB_PATH) as db:
        for book in books:
            cursor = await db.execute("SELECT id FROM books WHERE title = ? AND is_builtin = 1", (book["title"],))
            if await cursor.fetchone():
                continue
            path = os.path.join(texts_dir, book["filename"])
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                content = f.read().strip()
            await db.execute("INSERT INTO books (title, author, content, is_builtin, level, owner_id) VALUES (?, ?, ?, 1, ?, NULL)",
                             (book["title"], book["author"], content, book["level"]))
        await db.commit()
