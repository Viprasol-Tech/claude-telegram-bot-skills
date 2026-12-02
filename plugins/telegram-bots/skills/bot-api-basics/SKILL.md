---
name: bot-api-basics
description: Build Telegram bots on the Bot API correctly as it stands in late 2026 (Bot API 10.5) - BotFather setup and token handling, getUpdates vs webhooks (setWebhook parameters, the secret_token header, allowed ports, max_connections, allowed_updates, drop_pending_updates, 24-hour update retention), privacy mode in groups and what a bot can see, commands and deep links, file size limits, the local Bot API server for large files, and the 2025-2026 API changes that matter (getMe returning BotFullInfo in 10.5, setMySettings, streamed message drafts, Mini App origin hardening). Use when someone starts a Telegram bot, moves from polling to webhooks, wonders why the bot does not see group messages, or upgrades an old bot.
---

# Telegram Bot API basics

A bot is an HTTPS client of `https://api.telegram.org/bot<token>/<method>`.
Everything else (frameworks, hosting) sits on top of the rules below. Facts
checked 2 December 2026 against core.telegram.org (Bot API 10.5, 22 November
2026); sources in `reference.md`.

## Token

- Create the bot with @BotFather; the token is the bot's password. Keep it in
  an environment variable or secret store, never in code, logs, screenshots or
  a chat with an assistant. If it leaks, revoke it in BotFather (`/revoke`).
- Anything that logs full request URLs logs the token (it is in the path):
  scrub it from logs and error reports.

## Getting updates: polling or webhook

| | getUpdates (long polling) | Webhook |
|---|---|---|
| Good for | development, one small bot, no public HTTPS | production, many updates, serverless |
| Rule | cannot be used while a webhook is set | `setWebhook` disables getUpdates |

Updates wait on Telegram's side until you fetch them, but **no longer than 24
hours**. After a week without updates, the next `update_id` is random rather
than sequential.

`setWebhook` parameters:

| Parameter | Notes |
|---|---|
| `url` | HTTPS; ports **443, 80, 88 or 8443** only; empty string removes the webhook |
| `secret_token` | 1-256 chars of `A-Z a-z 0-9 _ -`; Telegram sends it in the `X-Telegram-Bot-Api-Secret-Token` header: **reject requests without it** |
| `max_connections` | 1-100, default 40 |
| `allowed_updates` | list the update types you handle; an empty list means all except `chat_member`, `message_reaction`, `message_reaction_count`; omitted keeps the previous setting |
| `drop_pending_updates` | true to skip the backlog after downtime |
| `certificate`, `ip_address` | self-signed certificate upload; fixed IP instead of DNS |

On any non-2xx response Telegram retries for a while and then gives up (no
published schedule). Return 200 fast and do slow work in a queue; a handler
that takes too long makes Telegram resend and you process twice. Deduplicate
by `update_id`.

## What a bot sees in groups (privacy mode)

With privacy mode on (the default), a bot in a group receives only:
commands addressed to it (`/cmd@your_bot`), general commands if it was the
last bot to post, messages sent via its inline mode, and replies to its
messages, plus service messages. Bots added as **admins receive all messages**.
Change it with `/setprivacy` in BotFather (re-add the bot to the group), or
from Bot API 10.5 with `setMySettings`. By default bots do not see other
bots' messages; since Bot API 10.0, bot-to-bot communication can be enabled
in BotFather or with `setMySettings(can_communicate_with_bots=True)` (the
Bots FAQ still states the old rule).

## Commands and deep links

- Commands: up to 32 characters, lowercase Latin letters, digits and underscores; set
  the menu with `setMyCommands` (per language and scope).
- Deep links: `https://t.me/your_bot?start=<payload>` delivers `/start <payload>`;
  the payload is up to 64 characters of `A-Z a-z 0-9 _ -` (use base64url for
  binary data, and never put secrets in it: it is visible and shareable).

## Files

| | Cloud Bot API | Local Bot API server |
|---|---|---|
| Download (`getFile`) | 20 MB | no limit; returns a local path |
| Upload (multipart) | 50 MB (photos 10 MB) | 2000 MB |
| Send by URL | photos 5 MB, other files 20 MB | - |

The local server (`tdlib/telegram-bot-api`, `--local` with your `api_id` and
`api_hash`) also allows HTTP webhooks on any port. Call `logOut` on the cloud
server first; the bot cannot switch back to the cloud for 10 minutes.

## 2025-2026 changes worth knowing

- **10.5 (Nov 2026)**: `getMe` now returns `BotFullInfo` (check your
  framework handles it); `setMySettings` changes privacy, inline and callback
  modes from code.
- **9.3-10.1**: `sendMessageDraft` (all bots since 9.5) and rich-message
  drafts stream partial replies, which suits AI bots better than editing a
  message repeatedly.
- **10.2**: cross-origin Mini App calls blocked by default from 20 July 2026
  (opt-out in BotFather).
- Frameworks lag the API: check which Bot API version your library supports
  (`frameworks`).
