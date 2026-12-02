---
name: frameworks
description: Choose and use a Telegram bot framework as they stand in late 2026 - python-telegram-bot 22 (Application, handlers, ConversationHandler, JobQueue extra, persistence; supports Bot API 10.0), aiogram 3.34 (Router, Dispatcher, FSM, magic filters; Bot API 10.5; upgrade to 3.33+ for token-leak fixes), grammY for Node.js and Deno (Bot API 10.5), Telegraf (no npm release since February 2024, stuck at Bot API 7.1), and Telethon (MTProto user clients, archived on GitHub, ban risks) - with minimal correct examples and how to run polling vs webhooks. Use when someone picks a library for a new Telegram bot, ports between frameworks, or wonders why a new Bot API feature is missing from their library.
---

# Telegram bot frameworks

The framework decides which Bot API features you can use and how updates,
state and concurrency work. Versions checked 2 December 2026 against PyPI,
npm and the projects' repositories; sources in `reference.md`.

## Which one

| Framework | Version | Bot API | Language | Notes |
|---|---|---|---|---|
| **aiogram** | 3.34.0 (Nov 2026) | 10.5 | Python 3.11+ | async, Router/Dispatcher, FSM, magic filters; **3.33 fixed three security advisories** incl. the token leaking in network errors |
| **python-telegram-bot** | 22.8 (Jun 2026) | 10.0 | Python 3.10+ | async `Application`, rich docs, ConversationHandler, JobQueue (extra), persistence |
| **grammY** | 1.48.0 (Nov 2026) | 10.5 | TypeScript / Node / Deno / Bun | plugin ecosystem, runs well serverless |
| Telegraf | 4.16.3 (Feb 2024) | 7.1 | Node | no npm release for nearly three years: avoid for new bots |
| Telethon | 1.46 (Nov 2026) | MTProto | Python | a **user/MTProto client**, not a Bot API framework; GitHub repo archived (moved to Codeberg) |

New in-API features (rich messages, drafts, widgets, `setMySettings`) reach
aiogram and grammY first; python-telegram-bot is a few versions behind, and
you can still call any method with raw HTTP while you wait.

## python-telegram-bot

```python
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Hi! Send me anything.")

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(update.message.text)

app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
app.run_polling(allowed_updates=Update.ALL_TYPES)
```

- Webhook instead (needs `pip install "python-telegram-bot[webhooks]"`):
  `app.run_webhook(listen="0.0.0.0", port=8443, url_path="bot",
  webhook_url="https://example.com/bot", secret_token=os.environ["TG_WEBHOOK_SECRET"])`.
- Scheduled jobs: `pip install "python-telegram-bot[job-queue]"`, then
  `app.job_queue.run_repeating(...)`.
- Multi-step dialogs: `ConversationHandler`; keep state across restarts with a
  persistence class.

## aiogram 3

```python
import asyncio, os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router()

@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Hi! Send me anything.")

@router.message(F.text)
async def echo(message: Message) -> None:
    await message.answer(message.text)

async def main() -> None:
    bot = Bot(os.environ["TELEGRAM_BOT_TOKEN"])
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

asyncio.run(main())
```

- State machines: `aiogram.fsm` with `StatesGroup`; use Redis storage
  (`pip install "aiogram[redis]"`, `RedisStorage`) in production so state
  survives restarts and multiple workers.
- Webhooks: `aiogram.webhook.aiohttp_server` with `SimpleRequestHandler(...,
  secret_token=...)`.

## grammY (TypeScript)

```ts
import { Bot } from "grammy";
const bot = new Bot(process.env.TELEGRAM_BOT_TOKEN!);
bot.command("start", (ctx) => ctx.reply("Hi! Send me anything."));
bot.on("message:text", (ctx) => ctx.reply(ctx.message.text));
bot.start();
```

For serverless, use `webhookCallback(bot, "std/http")` (or the adapter for
your platform) and verify the secret token.

## Telethon and user accounts

Telethon logs in as a **user** through MTProto (needs `api_id` and
`api_hash`). Telegram's terms: accounts that flood or spam through the API
are banned permanently, and unofficial clients are watched. Use it to read
your own channels or automate your own account carefully, never for mass
messaging, scraping other people's data or growth hacks. For bots, use the
Bot API frameworks above.

## Common to all

- One process per token receiving updates (polling or webhook), or a webhook
  behind a load balancer; two pollers on one token fight and drop updates.
- Handlers must be fast: offload slow work (AI calls, downloads) to tasks
  and reply when done.
- Pin the framework version and read its changelog before upgrading across a
  Bot API change (10.5 changed `getMe`).
