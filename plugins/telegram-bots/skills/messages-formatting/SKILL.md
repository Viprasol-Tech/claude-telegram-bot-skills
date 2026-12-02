---
name: messages-formatting
description: Send Telegram messages that never fail with "can't parse entities" or "message is too long" - MarkdownV2 escaping rules for normal text, code and link URLs, HTML parse mode and its allowed tags and entities, expandable blockquotes, the new date_time entity, why legacy Markdown should not be used, length limits counted in UTF-16 code units after entity parsing (4096 for messages, 1024 for captions), splitting long text safely, callback_data and keyboard rules, and when to send entities instead of a parse mode. Includes a tested escape, length and split tool. Use when a bot's formatted messages fail, emojis break length checks, or long reports need splitting.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/tg_format.py *)
---

# Formatting and message limits

The two most common Telegram bot errors are an unescaped character in
MarkdownV2 and a message over the length limit. Both are mechanical to avoid.
Facts checked 2 December 2026 against the Bot API formatting docs; sources
in `reference.md`.

## Tool

```bash
python ${CLAUDE_SKILL_DIR}/scripts/tg_format.py escape --mode md2 "Price: 1.25 (up 3%)!"
python ${CLAUDE_SKILL_DIR}/scripts/tg_format.py escape --mode html "a < b & c"
python ${CLAUDE_SKILL_DIR}/scripts/tg_format.py length "Rocket 🚀"
python ${CLAUDE_SKILL_DIR}/scripts/tg_format.py split --limit 4096 --mode md2 --file report.txt
```

## Pick a parse mode

| Mode | Use when | Escape |
|---|---|---|
| **HTML** | most bots: only `&`, `<`, `>` to escape | `&amp;` `&lt;` `&gt;`; also `"` as `&quot;` inside attribute values (the tool escapes all four) |
| **MarkdownV2** | you like Markdown and escape everything you insert | see below |
| `entities` (no parse mode) | text you did not write (user input, AI output) | nothing: you send offsets and lengths |
| Markdown (legacy) | never | kept only for backward compatibility; no nesting, no underline or spoilers |

## MarkdownV2 escaping

| Where | Escape with `\` |
|---|---|
| normal text | `_ * [ ] ( ) ~ ` > # + - = \| { } . !` and `\` itself |
| inside `pre` and `code` | only `` ` `` and `\` |
| inside `(...)` of an inline link or custom emoji | only `)` and `\` |

Any ASCII character (codes 1-126) may be escaped anywhere. Escape **every
dynamic value** (names, prices, URLs, AI output) before putting it into a
template, never the template's own markup. `__` is parsed greedily: separate
underline and italic with an empty bold entity `**`.

Expandable blockquote: MarkdownV2 `**>` ... `||`, HTML
`<blockquote expandable>`. Blockquotes do not nest. Bot API 9.5 added a
`date_time` entity (`<tg-time>` in HTML) that shows a time in each reader's
own time zone.

## Length limits

| Item | Limit |
|---|---|
| Message text | 1-4096 characters **after entity parsing** |
| Caption | 0-1024 after entity parsing |
| `callback_data` | 1-64 **bytes** (UTF-8) |
| Deep link `start` payload | 64 characters, `A-Z a-z 0-9 _ -` |

Telegram counts in **UTF-16 code units**: most emoji count 2, some
(skin tones, flags, families) more. `len()` in Python counts code points and
undercounts; entity offsets and lengths are UTF-16 as well. The tool's
`length` and `split` count UTF-16 units of the text you give them, so give
them the visible text (before adding markup), since Telegram's limits apply
after parsing. `split` never cuts inside an emoji sequence, flag or accented
letter, and keeps indentation. Split the **visible**
text first and escape each chunk afterwards: escape characters do not count
towards the limit, but cutting an escaped string can leave a dangling `\`.

## Keyboards and callbacks

- Inline keyboards send `callback_data`; always call
  `answerCallbackQuery` (even with no text) or the button spins.
- 64 bytes is small: store state server-side and put a short key in
  `callback_data`; never trust it (users can craft any value), so check
  permissions again in the handler.
- Reply keyboards replace the user's keyboard; remove them with
  `ReplyKeyboardRemove` when done.
