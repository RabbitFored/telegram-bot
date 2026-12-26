import logging

import regex as re
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

logger = logging.getLogger("tgbot")


def ikb(markdown):
    pattern = re.compile(r"\[([^][]+)\](\(((?:[^()]+|(?2))+)\))")

    rows = [r for r in markdown.split("\n") if r.strip()]
    keyboard = []

    for row in rows:
        buttons = []
        for match in pattern.finditer(row):
            text, _, data = match.groups()
            if "::" not in data:
                logger.warning("Skipping malformed keyboard button data: %s", data)
                continue
            btn_type, value = data.split("::", 1)

            if btn_type == "url":
                buttons.append(InlineKeyboardButton(text, url=value))
            elif btn_type == "data":
                buttons.append(InlineKeyboardButton(text, callback_data=value))
            else:
                logger.warning("Unknown keyboard type: %s", btn_type)

        if buttons:
            keyboard.append(buttons)

    return InlineKeyboardMarkup(keyboard)


generate_keyboard = ikb
