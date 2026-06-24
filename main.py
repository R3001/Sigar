import logging
from pathlib import Path

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler
)

from config import BOT_TOKEN

from database import Database

from handlers import (
    start,
    help_command,
    buy_command,
    buy_callback,
    stat_command,
    top_command,
    smoke_command,
    addmoney_command,
    removemoney_command,
    error_handler
)

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(
            "logs/bot.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

db = Database()
db.initialize()

application = (
    Application.builder()
    .token(BOT_TOKEN)
    .build()
)

application.add_handler(
    CommandHandler("start", start)
)

application.add_handler(
    CommandHandler("help", help_command)
)

application.add_handler(
    CommandHandler("buy", buy_command)
)

application.add_handler(
    CallbackQueryHandler(
        buy_callback,
        pattern="^buy_"
    )
)

application.add_handler(
    CommandHandler("stat", stat_command)
)

application.add_handler(
    CommandHandler("top", top_command)
)

application.add_handler(
    CommandHandler("smoke", smoke_command)
)

application.add_handler(
    CommandHandler(
        "addmoney",
        addmoney_command
    )
)

application.add_handler(
    CommandHandler(
        "removemoney",
        removemoney_command
    )
)

application.add_error_handler(
    error_handler
)

if __name__ == "__main__":

    print("Bot Started...")

    application.run_polling(
        drop_pending_updates=True
    )