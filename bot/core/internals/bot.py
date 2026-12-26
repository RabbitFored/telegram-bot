import inspect

from pymongo import AsyncMongoClient
from pyrogram import Client

from ..shared import CONFIG

pyrogram_cfg = CONFIG.settings.get("pyrogram", {}) if isinstance(CONFIG.settings, dict) else {}
client_name = pyrogram_cfg.get("client_name") or CONFIG.settings.get("app_name", "bot")

client_kwargs = {
    "api_id": CONFIG.apiID,
    "api_hash": CONFIG.apiHASH,
    "bot_token": CONFIG.botTOKEN,
    "session_string": CONFIG.session_string,
    "plugins": {
        "root": CONFIG.settings.get("plugins", {}).get("dir", "bot/plugins"),
        "exclude": CONFIG.settings.get("plugins", {}).get("exclude", []),
    },
    "test_mode": bool(pyrogram_cfg.get("test_mode", False)),
    "in_memory": bool(pyrogram_cfg.get("in_memory_session", False)),
    "ipv6": bool(pyrogram_cfg.get("use_ipv6", False)),
    "proxy": pyrogram_cfg.get("proxy") or None,
}

# Pass optional fork-specific kwargs only when supported by the installed Client signature.
supported_params = inspect.signature(Client.__init__).parameters
if "alt_port" in supported_params:
    client_kwargs["alt_port"] = bool(pyrogram_cfg.get("alt_port", False))

if bool(pyrogram_cfg.get("use_mongodb_for_session", False)) and "mongodb" in supported_params:
    client_kwargs["mongodb"] = {
        "connection": AsyncMongoClient(CONFIG.mongouri),
        "remove_peers": False,
    }

bot = Client(client_name, **client_kwargs)
