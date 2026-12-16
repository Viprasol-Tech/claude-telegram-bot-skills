<div align="center">

<img src=".github/social-preview.png" alt="Claude Telegram Bot Skills: Claude Code skills for Telegram bots and Mini Apps on Bot API 10.5." width="100%">

# Claude Telegram Bot Skills: Bots, Mini Apps and Stars Payments

Claude Code skills for Telegram bots and Mini Apps, current to Bot API 10.5.

**Webhooks · aiogram, python-telegram-bot, grammY · MarkdownV2 and limits · broadcasts · Mini App auth · Stars payments · security**<br>
No more "can't parse entities", no more 429 floods, no more trusting initDataUnsafe.

[![Stars](https://img.shields.io/github/stars/Viprasol-Tech/claude-telegram-bot-skills?style=for-the-badge&logo=github&color=d9ae58)](https://github.com/Viprasol-Tech/claude-telegram-bot-skills/stargazers)
[![License: MIT](https://img.shields.io/badge/license-MIT-25342f?style=for-the-badge)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skills_%2B_plugin-d97757?style=for-the-badge)](https://code.claude.com/docs/en/skills)
[![Skills](https://img.shields.io/badge/skills-6-765820?style=for-the-badge)](#-whats-inside)
[![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/claude-telegram-bot-skills/ci.yml?branch=main&style=for-the-badge&label=tests)](https://github.com/Viprasol-Tech/claude-telegram-bot-skills/actions/workflows/ci.yml)

[Quick start](#-quick-start) · [What's inside](#-whats-inside) · [Examples](#-just-ask) · [Scripts](#-bundled-scripts) · [Questions](#-questions-people-ask) · [Changelog](CHANGELOG.md)

</div>

---

## 💬 Just ask

Install once, then talk to Claude Code normally. The right skill loads by itself.

```text
> Build an aiogram 3 bot with a webhook that verifies Telegram's secret token.
> My bot fails with "can't parse entities" when prices have dots. Fix the formatting.
> Send a daily alert to 50,000 users without hitting 429s.
> Validate Mini App initData in my FastAPI backend.
> Sell a monthly subscription in Telegram Stars.
> Why doesn't my bot see messages in the group?
```

## 📦 What's inside

| Skill | What it does |
| --- | --- |
| 🤖 **`bot-api-basics`** | Tokens, polling vs **webhooks with `secret_token`**, ports, 24-hour retention, **privacy mode**, deep links, file limits, local Bot API server, what changed up to **Bot API 10.5**. |
| 🧰 **`frameworks`** | **aiogram 3.34**, **python-telegram-bot 22**, **grammY** (all checked), why to avoid Telegraf for new bots, Telethon's ban risks. |
| ✍️ **`messages-formatting`** | **MarkdownV2 escaping** by context, HTML mode, limits in **UTF-16 units**, safe splitting, callback data. Ships a **formatter**. |
| 📣 **`rate-limits-broadcasts`** | 1/s per chat, 20/min per group, ~30/s bulk, **`retry_after`**, a send queue, paid broadcasts, blocked users. |
| 💫 **`mini-apps-payments`** | **initData validation** (and the classic key-order bug), Log In With Telegram, **Stars (XTR)** invoices, 10-second pre-checkout, subscriptions, refunds. Ships a **validator**. |
| 🔐 **`bot-security-ops`** | Token hygiene, webhook verification, admin checks by user id, Telegram's **developer terms**, deployment, alert and signal bots. |

Facts come from core.telegram.org and each framework's releases (checked
2 December 2026) and are linked in every skill's `reference.md`.

## ⚡ Quick start

**Option A: Claude Code plugin (recommended)**

```bash
claude plugin marketplace add Viprasol-Tech/claude-telegram-bot-skills
claude plugin install telegram-bots@claude-telegram-bot-skills
```

Skills are then available as `/telegram-bots:<skill>` and load automatically
when your request matches.

Want every Viprasol plugin? Add the [Viprasol marketplace](https://github.com/Viprasol-Tech/claude-plugins) once:
`claude plugin marketplace add Viprasol-Tech/claude-plugins`, then
`claude plugin install <plugin>@viprasol`.

**Option B: the open `skills` installer** ([skills.sh](https://skills.sh), needs Node.js)

```bash
npx skills add Viprasol-Tech/claude-telegram-bot-skills --agent claude-code
```

Choose all skills when it asks: some of them share a script.

**Option C: installer** (copies the skills to `~/.claude/skills`, replacing
any existing skills with the same names)

```bash
git clone https://github.com/Viprasol-Tech/claude-telegram-bot-skills
cd claude-telegram-bot-skills
bash install.sh                                        # macOS / Linux
powershell -ExecutionPolicy Bypass -File install.ps1   # Windows
```

No bot token needed to use the skills. The scripts need only Python 3.10+.

## 🧰 Bundled scripts

**`tg_format.py`** - escape for MarkdownV2 and count length the way Telegram does:

```text
$ python tg_format.py escape --mode md2 "BTC hit 97,450.5 (+3.2%) - alert #12!"
BTC hit 97,450\.5 \(\+3\.2%\) \- alert \#12\!

$ python tg_format.py length --file report.txt
5879 UTF-16 units (5759 characters): message limit 4096 TOO LONG, caption limit 1024 TOO LONG

$ python tg_format.py split --limit 4096 --mode md2 --file report.txt
----- chunk 1/2: 4066 visible units -----
...
```

`len()` said 5759; Telegram counts 5879, because each 📈 is two UTF-16 units.

**`webapp_auth.py`** - verify Mini App `initData` (or legacy Login Widget data)
before trusting the user id:

```text
$ python webapp_auth.py initdata "$INIT_DATA" --max-age 3600     # TELEGRAM_BOT_TOKEN set beforehand
VALID: user id 42 (ada), auth_date 1796219696

$ python webapp_auth.py initdata "$INIT_DATA_WITH_NAME_CHANGED"
INVALID: hash mismatch: data was altered, or it was signed for a different bot token
```

The algorithm was cross-checked against aiogram 3.34's own validator.

## ❓ Questions people ask

### Why does my Telegram bot get a 429 error with retry_after?

As of December 2026, Telegram answers excess sending with HTTP 429 and a `retry_after` value, and it does not publish exact quotas. Its guidance is about 1 message per second in one chat, 20 messages per minute in one group and about 30 messages per second across all chats. Wait the `retry_after` seconds for that scope before sending again.
[More on this](plugins/telegram-bots/skills/rate-limits-broadcasts/SKILL.md)

### Why does my Telegram bot not see messages in a group?

Privacy mode is on by default. A Telegram bot in a group then receives only commands addressed to it, replies to its messages, messages sent via its inline mode and service messages. Bots added as admins receive all messages. Change the setting with `/setprivacy` in BotFather and re-add the bot to the group.
[More on this](plugins/telegram-bots/skills/bot-api-basics/SKILL.md)

### How do I validate Telegram Mini App initData on my server?

Build a data-check-string from every field except `hash`, sorted by key. Compute the secret key as HMAC_SHA256 with the constant WebAppData as the key and the bot token as the message. Swapping them is the classic bug. Compare the result with `hash` in constant time, then reject old `auth_date` values.
[More on this](plugins/telegram-bots/skills/mini-apps-payments/SKILL.md)

### Why was my Telegram Stars payment cancelled?

Telegram cancels the payment if the bot does not answer the `pre_checkout_query` within 10 seconds. Answer with `ok=True`, or with `ok=False` and a reason. Digital goods and services must use Stars, currency `XTR`. Deliver only after `successful_payment`, and keep the pre-checkout handler cheap.
[More on this](plugins/telegram-bots/skills/mini-apps-payments/SKILL.md)

Answers come from the linked skills, checked in November and December 2026. Rules, fees and limits change, so confirm one before you rely on it.

## 🗂️ Repository layout

```text
.claude-plugin/marketplace.json          marketplace manifest
plugins/telegram-bots/
  .claude-plugin/plugin.json             plugin manifest
  skills/<skill>/SKILL.md                one folder per skill
  skills/<skill>/reference.md            sources
  skills/messages-formatting/scripts/tg_format.py
  skills/mini-apps-payments/scripts/webapp_auth.py
tests/validate_repo.py                   CI: manifests, frontmatter, links, scripts
```

## ⚠️ Disclaimer

Follow Telegram's Terms of Service and Bot Platform Developer Terms: no spam,
an accessible privacy policy, and only the data your bot needs. Viprasol Tech
is not affiliated with Telegram or any framework mentioned here.

## 🤝 Contributing

Corrections that link core.telegram.org or the framework's docs are the most
valuable contribution: the Bot API changes every few weeks. See
[CONTRIBUTING.md](CONTRIBUTING.md) and run `python tests/validate_repo.py`
before opening a PR. More free Claude Code packs from Viprasol:
[claude-youtube-analytics-skills](https://github.com/Viprasol-Tech/claude-youtube-analytics-skills) ·
[claude-mt5-skills](https://github.com/Viprasol-Tech/claude-mt5-skills) ·
[claude-trading-risk-skills](https://github.com/Viprasol-Tech/claude-trading-risk-skills) ·
[claude-execution-tca-skills](https://github.com/Viprasol-Tech/claude-execution-tca-skills) ·
[claude-discord-bot-skills](https://github.com/Viprasol-Tech/claude-discord-bot-skills) ·
[claude-freqtrade-skills](https://github.com/Viprasol-Tech/claude-freqtrade-skills) ·
[claude-whatsapp-business-skills](https://github.com/Viprasol-Tech/claude-whatsapp-business-skills) ·
[claude-voice-agent-skills](https://github.com/Viprasol-Tech/claude-voice-agent-skills) ·
[claude-fintech-skills](https://github.com/Viprasol-Tech/claude-fintech-skills) ·
[claude-india-stack-skills](https://github.com/Viprasol-Tech/claude-india-stack-skills) ·
[claude-trading-skills](https://github.com/Viprasol-Tech/claude-trading-skills) ·
[claude-tradingview-automation-skills](https://github.com/Viprasol-Tech/claude-tradingview-automation-skills) ·
[claude-broker-api-skills](https://github.com/Viprasol-Tech/claude-broker-api-skills) ·
[claude-crypto-bot-skills](https://github.com/Viprasol-Tech/claude-crypto-bot-skills) ·
[claude-ai-trading-agent-skills](https://github.com/Viprasol-Tech/claude-ai-trading-agent-skills) ·
[claude-backtesting-skills](https://github.com/Viprasol-Tech/claude-backtesting-skills) ·
[claude-prediction-market-skills](https://github.com/Viprasol-Tech/claude-prediction-market-skills) ·
[claude-options-trading-skills](https://github.com/Viprasol-Tech/claude-options-trading-skills) ·
[claude-prop-firm-skills](https://github.com/Viprasol-Tech/claude-prop-firm-skills) ·
[claude-market-data-skills](https://github.com/Viprasol-Tech/claude-market-data-skills) ·
[claude-ml-trading-skills](https://github.com/Viprasol-Tech/claude-ml-trading-skills) ·
[claude-video-editing-skills](https://github.com/Viprasol-Tech/claude-video-editing-skills) ·
[claude-audio-editing-skills](https://github.com/Viprasol-Tech/claude-audio-editing-skills).

## 📬 Contact — Viprasol Tech Private Limited

Need a Telegram bot or Mini App built and run properly? We build them.

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

## License

[MIT](LICENSE) © 2026 Viprasol Tech Private Limited
