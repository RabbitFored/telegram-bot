import logging
import os
from logging.handlers import RotatingFileHandler

from ...shared import CONFIG

units = {"B": 1, "KB": 10**3, "MB": 10**6, "GB": 10**9, "TB": 10**12}


def get_bytes(size):
    number, unit = [string.strip() for string in size.split()]
    return int(float(number) * units[unit])


formatter = logging.Formatter(
    "%(asctime)s - [%(filename)s:%(lineno)d] - %(name)s - %(levelname)s - %(message)s"
)

file_logger = CONFIG.settings.get("logging", {}).get("handlers", {}).get("file")
if file_logger:
    path = file_logger.get("path", "logs/bot.log")
    log_dir, _ = os.path.split(path)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    maxBytes = get_bytes(file_logger.get("maxSize", "1 MB"))
    backupCount = int(file_logger.get("backupCount", 5))
    tlevel = file_logger.get("level", "DEBUG")

    fileHandler = RotatingFileHandler(
        path,
        maxBytes=maxBytes,
        backupCount=backupCount,
    )
    fileHandler.setLevel(logging._nameToLevel.get(tlevel.upper(), logging.DEBUG))
    fileHandler.setFormatter(formatter)
else:
    fileHandler = None
