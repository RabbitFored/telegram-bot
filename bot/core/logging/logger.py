import logging

from ..shared import CONFIG
from .handlers import handlers

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - [%(filename)s:%(lineno)d] - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
)

logger = logging.getLogger("tgbot")
root_logger = logging.getLogger()

myloggers = CONFIG.settings.get("logging", {}).get("loggers", {})

for col, cfg in myloggers.items():
    for name in col.split(","):
        tlogger = logging.getLogger(name.strip())

        tlevel = (cfg or {}).get("level", "INFO")
        tlogger.setLevel(logging._nameToLevel.get(tlevel.upper(), logging.INFO))

        for thandler in (cfg or {}).get("handlers", []):
            thandler = thandler.strip()
            if thandler in handlers and handlers[thandler] is not None:
                tlogger.addHandler(handlers[thandler])
            else:
                root_logger.warning("Skipping unknown/disabled handler: %s", thandler)
