# THEOSTRICH Modular Telegram Bot

A modular, plugin-driven Telegram bot starter kit built with **Kurigram[fast]** (MTProto), **Quart**, **PyMongo Async**, **httpx**, and **Telegram Stars** subscription support.

## Features

- **Plugin-first architecture** — Auto-loads local plugins from `bot/plugins/` and optional remote plugin packs from [telegram-bot-plugins](https://github.com/RabbitFored/telegram-bot-plugins) (`admin`, `botlist`, `misc`, `payments`, `system`).
- **Optional async web server (`Quart`)** — Toggle with `ENABLE_WEB=true|false` or `settings.yaml -> web.enabled`, including a built-in `/health` JSON endpoint for Docker/CapRover/orchestrators.
- **MTProto + Bot API 10.x hybrid** — Full MTProto power (2 GB+ files, history, direct DC streaming) via `kurigram[fast]`, plus an async `abotapi()` (`httpx`) helper for calling new Bot API 10.x HTTP methods directly (`sendMessageDraft`, `setMySettings`, Interactive Widgets).
- **Database & sessions** — Native async MongoDB (`pymongo.AsyncMongoClient`), optional MongoDB session persistence when supported by the client, and optional Redis extra (`pip install ".[redis]"`).
- **i18n & logging** — YAML-based translations (`bot/translation/`) plus file & Telegram channel log handlers.
- **Modern runtime** — Python 3.11+ (`python:3.12-slim` + `uv` in Docker), `pyproject.toml`, and `docker-compose.yml`.

## Quick Start (Local)

```bash
cp .env.example .env
# Fill in apiID, apiHASH, botTOKEN, and MONGOURI

# Using uv (recommended)
uv pip install -e ".[dev]"

# Or standard pip
pip install -r requirements.txt

python3 -m bot
```

## Quick Start (Docker Compose)

```bash
cp .env.example .env
# Fill in apiID, apiHASH, botTOKEN

docker compose up --build -d
# Optional Redis profile:
# docker compose --profile redis up --build -d
```

Healthcheck: `http://localhost:5000/health`

## Configuration

- **Environment variables** (see [`.env.example`](.env.example)): `apiID`, `apiHASH`, `botTOKEN`, `MONGOURI`, `DATABASE`, `ENABLE_WEB`, `PORT`, `baseURL`, `DEV`.
- **App settings**: [`settings.yaml`](settings.yaml) (or `settings-dev.yaml` when `DEV=true`).

## Project Structure

```text
bot/
├── __init__.py          # Bootstrapping, plugin loader, translator, ProcessManager
├── __main__.py          # Config-driven entrypoint (bot only or bot + Quart web)
├── core/
│   ├── database/        # MongoDB (motor) & optional Redis backends
│   ├── internals/       # Pyrofork client & Quart web server (/ and /health)
│   ├── logging/         # File & Telegram log handlers
│   ├── models/          # Data models
│   ├── process/         # Background process manager
│   └── shared/          # Environment & YAML config loader
├── plugins/             # Local bot plugins
└── translation/         # YAML language packs
```

## Tests

```bash
pytest
```

## Links

- Community: [@theostrich](https://t.me/theostrich) | [@ostrichdiscussion](https://t.me/ostrichdiscussion)
- Plugins: [RabbitFored/telegram-bot-plugins](https://github.com/RabbitFored/telegram-bot-plugins)
- License: [MPL-2.0](LICENSE)
