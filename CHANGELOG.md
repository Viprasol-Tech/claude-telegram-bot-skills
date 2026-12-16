# Changelog

All notable changes are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-16

### Fixed
- Skill headers that were not valid YAML, so strict readers could skip the skill; the tests now check this.

## [1.0.0] - 2026-12-02

### Added
- `telegram-bots` Claude Code plugin with 6 skills: `bot-api-basics`,
  `frameworks`, `messages-formatting`, `rate-limits-broadcasts`,
  `mini-apps-payments`, `bot-security-ops`.
- `tg_format.py`: MarkdownV2 and HTML escaping, UTF-16 length checks and safe
  splitting for Telegram's message and caption limits.
- `webapp_auth.py`: Mini App initData and legacy Login Widget validation,
  cross-checked against aiogram 3.34.
- python-telegram-bot 22.8 and aiogram 3.34 examples were checked offline.
