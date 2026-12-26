import os

from dotenv import load_dotenv
from .settings import settings

load_dotenv()


def _parse_bool(value, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


class config:
    def __init__(self):
        self.apiID = os.environ.get("apiID", None)
        self.apiHASH = os.environ.get("apiHASH", None)
        self.botTOKEN = os.environ.get("botTOKEN", None)
        self.session_string = os.environ.get("sessionString", None)
        self.mongouri = os.environ.get("MONGOURI", "")
        self.baseURL = os.environ.get("baseURL", "")
        self.port = int(os.environ.get("PORT", 5000))
        self.database = os.environ.get("DATABASE", "telegrambot")
        web_default = settings.get("web", {}).get("enabled", True) if isinstance(settings, dict) else True
        self.enable_web = _parse_bool(os.environ.get("ENABLE_WEB"), default=web_default)
        self.settings = settings
        self.me = None

    def get_group(self, group):
        groups = self.settings.get("groups", {})
        return groups.get(group, [])

    def in_group(self, userID, group):
        return userID in self.get_group(group)


