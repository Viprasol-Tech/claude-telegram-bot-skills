# Contributing

Thanks for helping people build Telegram bots that work and stay safe. Fixes, new skills, better
checklists and corrections are all welcome.

## Ways to help

- **Fix a fact.** The Bot API changes every few weeks; link core.telegram.org or the framework's docs for every fact. If a rule, limit
  or header is out of date, open a PR with a link to the official source.
- **Improve a skill.** Each skill is a folder in `plugins/telegram-bots/skills/`
  with a `SKILL.md` (YAML frontmatter `name` + `description`, then instructions).
- **Add a skill.** Same layout. Keep `SKILL.md` under 500 lines; put long
  reference material in a separate file linked from it.
- **Improve the scripts** in `messages-formatting/scripts` and `mini-apps-payments/scripts`.
  They must stay standard-library only and keep their `--self-test` passing.

## Before you open a PR

```bash
python tests/validate_repo.py
python -X utf8 plugins/telegram-bots/skills/messages-formatting/scripts/tg_format.py --self-test
python -X utf8 plugins/telegram-bots/skills/mini-apps-payments/scripts/webapp_auth.py --self-test
```

Code must run as written against a test bot (say so if an example was not
run); never include bot tokens, chat ids or anyone's personal data.

## Ground rules

- Accuracy over volume: cite official docs for platform facts.
- Terms-of-service notes are general information, not legal advice; cite core.telegram.org or the framework's docs.
- Never include personal data, account ids or keys.
