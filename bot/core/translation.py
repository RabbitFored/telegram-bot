import os

import yaml

from . import logger
from .shared import CONFIG


class Translator:
    def __init__(self, dir, default_language="en"):
        self.default_language = default_language
        self.use_from_env = CONFIG.settings.get("translation", {}).get("use_from_env", False)
        self.translations = {}
        translation_dir = dir
        for filename in os.listdir(translation_dir):
            if filename.endswith(".yaml"):
                lang = os.path.splitext(filename)[0]
                self.translations[lang] = self.load_translations(translation_dir, lang)

    def load_translations(self, translation_dir, lang):
        try:
            with open(os.path.join(translation_dir, f"{lang}.yaml"), "r") as file:
                return yaml.safe_load(file) or {}
        except FileNotFoundError:
            if lang != self.default_language:
                logger.warning(
                    "Translation file for language '%s' not found. Falling back to '%s'.",
                    lang,
                    self.default_language,
                )
                return self.load_translations(translation_dir, self.default_language)
            logger.error(
                "Translation file for default language '%s' not found.",
                self.default_language,
            )
            return {}

    def get(self, key, lang=None, **kwargs):
        if lang is None:
            lang = self.default_language
        env_key = f"TR_{key.upper()}"
        if self.use_from_env and env_key in os.environ:
            translation = os.environ[env_key]
        else:
            translation = (self.translations.get(lang) or {}).get(key)
        if not translation:
            logger.warning("Missing translation for key '%s' in language '%s'.", key, lang)
            if lang != self.default_language:
                translation = (self.translations.get(self.default_language) or {}).get(key, key)
            else:
                translation = key
        if kwargs:
            translation = translation.format(**kwargs)
        return translation.replace("\\n", "\n")
