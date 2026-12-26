import html
import logging
import queue
import threading

from ...shared import CONFIG
from ...utils import botapi, chunkstring


class TelegramHandler(logging.Handler):
    def __init__(self, chat_id, thread_id=None, chunk=4000, level=logging.NOTSET):
        super().__init__(level)
        self.chat_id = chat_id
        self.thread_id = thread_id
        self.chunk_size = max(1, min(int(chunk), 4000))
        self._queue: queue.Queue = queue.Queue(maxsize=500)
        self._local = threading.local()
        self._worker = threading.Thread(target=self._run_worker, daemon=True)
        self._worker.start()

    def _run_worker(self):
        self._local.in_emit = True
        while True:
            data = self._queue.get()
            try:
                botapi("sendMessage", data)
            except Exception:
                # Never recursively log failures from the log handler itself.
                pass
            finally:
                self._queue.task_done()

    def emit(self, record):
        if getattr(self._local, "in_emit", False):
            return
        try:
            log_entry = self.format(record)
            logs = chunkstring(log_entry, self.chunk_size)
            for log in logs:
                safe_log = html.escape(log)
                data = {
                    "chat_id": self.chat_id,
                    "text": f"<code>{safe_log}</code>",
                    "parse_mode": "html",
                }
                if self.thread_id:
                    data["message_thread_id"] = self.thread_id
                try:
                    self._queue.put_nowait(data)
                except queue.Full:
                    break
        except Exception:
            self.handleError(record)


formatter = logging.Formatter("%(levelname)s - %(message)s")

tg_logger = CONFIG.settings.get("logging", {}).get("handlers", {}).get("telegram")

if tg_logger:
    root_logger = logging.getLogger()

    log_chat = tg_logger.get("chat", None)
    if log_chat:
        log_thread = tg_logger.get("thread", None)
        chunk = tg_logger.get("chunk", 4000)
        tlevel = tg_logger.get("level", "INFO")
        tgHandler = TelegramHandler(chat_id=log_chat, thread_id=log_thread, chunk=chunk)
        tgHandler.setFormatter(formatter)
        tgHandler.setLevel(logging._nameToLevel.get(tlevel.upper(), logging.INFO))
    else:
        root_logger.warning("No chat ID for logging")
        tgHandler = None
else:
    tgHandler = None
