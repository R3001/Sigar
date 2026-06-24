from telegram import InlineKeyboardButton
from telegram import InlineKeyboardMarkup

from shop import CIGARETTES


def buy_keyboard():

    keyboard = []

    for key, item in CIGARETTES.items():

        keyboard.append([
            InlineKeyboardButton(
                text=f"{item['name']} | {item['price']} چوق",
                callback_data=f"buy_{key}"
            )
        ])

    return InlineKeyboardMarkup(keyboard)