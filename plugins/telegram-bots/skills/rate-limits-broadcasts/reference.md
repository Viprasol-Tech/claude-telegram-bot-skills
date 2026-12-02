# Sources (checked 2 December 2026)

- Bots FAQ, "My bot is hitting limits" (1/s per chat, 20/min per group, ~30/s bulk, 8-12 h broadcasts): https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this
- ResponseParameters.retry_after: https://core.telegram.org/bots/api#responseparameters
- Paid broadcasts (allow_paid_broadcast, up to 1000/s, 0.1 Stars per message): https://core.telegram.org/bots/api#paid-broadcasts
- Bot Platform Developer Terms (no spam; paid broadcast eligibility): https://telegram.org/tos/bot-developers
- sendMessageDraft: https://core.telegram.org/bots/api#sendmessagedraft
- python-telegram-bot RetryAfter (int now, timedelta in a future major version): https://docs.python-telegram-bot.org/en/stable/telegram.error.html

Conflict: the Bot API gives paid-broadcast eligibility as 10,000 Stars; the FAQ
and developer terms say 100,000 Stars and 100,000 monthly active users.
