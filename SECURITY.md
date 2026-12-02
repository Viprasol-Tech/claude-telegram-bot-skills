# Security policy

## Reporting a vulnerability

Please report security problems privately through
[GitHub security advisories](https://github.com/Viprasol-Tech/claude-telegram-bot-skills/security/advisories/new)
or by email to [support@viprasol.com](mailto:support@viprasol.com). Do not open a public issue.
We aim to reply within 3 working days.

## Scope

- The bundled scripts (`tg_format.py`, `webapp_auth.py`) work on text you pass
  in and make no network calls. `webapp_auth.py` reads the bot token only from
  the TELEGRAM_BOT_TOKEN environment variable, never from arguments.
- Skill instructions that could lead an assistant to leak a bot token, skip
  webhook or Mini App data verification, or send unsolicited messages.

## Keep secrets out of chats

These skills never need your token. Never paste a bot token, a webhook
secret or users' data into an issue, pull request or chat. If a token has
been exposed, revoke it with @BotFather (/revoke) immediately.
