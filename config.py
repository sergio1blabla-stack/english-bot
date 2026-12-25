import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set")

# Railway sets RAILWAY_VOLUME_MOUNT_PATH when a volume is attached to the service.
DB_PATH = os.path.join(os.getenv("RAILWAY_VOLUME_MOUNT_PATH", ""), "bot.db")
