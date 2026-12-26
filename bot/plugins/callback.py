import re

from pyrogram import Client, enums
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot import ProcessManager, logger, strings
from bot.core import filters as fltr
from bot.core import utils

# Explicitly register any callbacks allowed to be dispatched via `cf_<key>`.
# Never use dynamic importlib on user-controlled callback_data.
CALLBACK_ALLOWLIST = {}

# Restrict `ct_` text lookups to simple safe key names matching `^[a-zA-Z0-9_]+$`.
_SAFE_KEY_RE = re.compile(r"^[a-zA-Z0-9_]+$")


@Client.on_callback_query(fltr.on_marker("cf"))
async def change_function(client, query):
    key = query.data[3:]
    func = CALLBACK_ALLOWLIST.get(key)
    if not callable(func):
        logger.warning("Blocked unauthorized/unknown cf_ callback '%s' from %s", key, query.from_user.id)
        await query.answer("Action not available.", show_alert=True)
        return
    await query.answer()
    target_msg = query.message.reply_to_message if query.message else None
    if not target_msg:
        await query.answer("Original message not found.", show_alert=True)
        return
    await func(client, target_msg)


@Client.on_callback_query(fltr.on_marker("ct"))
async def change_text(client, query):
    to_get = query.data[3:]
    if not _SAFE_KEY_RE.match(to_get):
        await query.answer("Invalid request.", show_alert=True)
        return
    await query.answer()
    text = strings.get(f"{to_get}_txt")
    if text:
        await query.message.edit(text)


@Client.on_callback_query(fltr.on_marker("ps") & fltr.group("admin"))
async def ps(client, query):
    try:
        pid = int(query.data.split("_")[-1])
    except ValueError:
        await query.answer("Invalid process ID.", show_alert=True)
        return

    process = ProcessManager.get_process(pid)
    if process:
        keyboard = [
            [
                InlineKeyboardButton("Check Progress", callback_data=f"ps_{process.process_id}"),
            ]
        ]
        success = process.data.get("x", 0)
        failed = process.data.get("failed", 0)
        total = process.data.get("total", 0)

        count = success + failed
        bar, percentage = utils.progressBar(count, total) if total else ("", 0)

        text = f"""
<b>BROADCASTING {count} of {total}</b>
success: {success}
failed: {failed}

| {bar} | {percentage}%
        """
        try:
            await query.message.edit(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode=enums.ParseMode.HTML,
            )
        except Exception as e:
            logger.error("Failed to update broadcast progress: %s", e)
        await query.answer(f"Broadcasting {count} of {total}")
    else:
        await query.answer("No broadcast process is running")
