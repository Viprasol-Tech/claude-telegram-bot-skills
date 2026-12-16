---
name: rate-limits-broadcasts
description: Send Telegram messages at scale without 429 floods or bans - the Bot API flood limits (about one message per second per chat, 20 per minute in a group, about 30 per second for bulk notifications), honouring retry_after, building a per-chat and global send queue, broadcasting to many users over hours, paid broadcasts up to 1000 messages per second for Stars (and the conflicting eligibility rules), handling blocked users and deleted chats, and the anti-spam rules in Telegram's developer terms. Use when a bot sends notifications or alerts to many users or groups, hits "Too Many Requests" (retry after N), or plans a broadcast.
---

# Rate limits and broadcasts

Telegram does not publish exact quotas: it publishes guidance and answers
excess with HTTP 429 and a `retry_after`. Design for the guidance and obey
`retry_after` every time. Facts checked 2 December 2026 against the Bots FAQ,
the Bot API and the developer terms; sources in `reference.md`.

## The limits

| Scope | Guidance |
|---|---|
| One chat | about 1 message per second (short bursts are tolerated, then 429) |
| One group | 20 messages per minute |
| All chats, bulk notifications | about 30 messages per second |
| Paid broadcasts (`allow_paid_broadcast`) | up to 1000 messages per second, 0.1 Stars per message above the free 30/s, charged only for delivered messages |

Paid-broadcast eligibility is inconsistent across Telegram's pages: the Bot
API says a balance of at least 10,000 Stars; the FAQ and developer terms say
100,000 Stars and 100,000 monthly active users. Plan for the stricter one.

## A send queue that works

1. One queue per bot (token), shared by every worker.
2. Two buckets: a global one (stay under ~25-30/s) and one per chat (1/s;
   groups 20/min).
3. On 429: wait `parameters.retry_after` seconds **for that scope** before
   sending again, then continue. Do not retry immediately and do not count the
   failed send as sent.
4. On 403 "bot was blocked by the user" or "user is deactivated", and on
   400 "chat not found": mark the chat inactive and stop sending to it.
5. Persist the queue: a crash must not resend everything or drop the rest.

```python
import asyncio
from datetime import timedelta
from telegram.error import BadRequest, Forbidden, RetryAfter

def seconds(x) -> float:                      # PTB 22.x gives int now, timedelta in a future major version
    return x.total_seconds() if isinstance(x, timedelta) else float(x)

async def send_safely(bot, chat_id, text, on_blocked):
    while True:
        try:
            return await bot.send_message(chat_id, text)
        except RetryAfter as e:               # HTTP 429: wait exactly as long as Telegram says
            await asyncio.sleep(seconds(e.retry_after) + 0.5)
        except Forbidden:                     # blocked by the user, or the user is deactivated
            on_blocked(chat_id)
            return None
        except BadRequest as e:               # e.g. "chat not found": stop sending there
            if "chat not found" in str(e).lower():
                on_blocked(chat_id)
                return None
            raise
```

(python-telegram-bot; aiogram raises `TelegramRetryAfter` with `.retry_after`
and `TelegramForbiddenError`.)

## Broadcasting to many users

- At about 30/s, 100,000 users take about an hour; Telegram's FAQ suggests
  spreading large broadcasts over 8-12 hours.
- Send to users who opted in, with a way to stop (`/stop` or a settings
  button); unsolicited messages break Telegram's developer terms and get
  bots reported and limited.
- Prefer one channel post over messaging every user when the content is the
  same for everyone.
- For alerts (trading signals, monitoring): collapse bursts into one message
  per chat per interval instead of one message per event.

## Groups and channels

- Stay under 20 messages a minute per group: batch updates into one edited
  status message rather than many new ones.
- Streaming AI answers: use `sendMessageDraft` (Bot API 9.3+, all bots since
  9.5) instead of editing a message every few tokens.
