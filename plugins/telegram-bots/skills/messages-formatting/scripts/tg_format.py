#!/usr/bin/env python3
"""Escape, measure and split text for Telegram messages the way Telegram counts it.

Part of claude-telegram-bot-skills by Viprasol Tech Private Limited.

Telegram measures text in UTF-16 code units (an emoji like 🚀 counts 2), limits
messages to 4096 and captions to 1024 units after entity parsing, and rejects
MarkdownV2 text with an unescaped special character ("can't parse entities").

  python tg_format.py escape --mode md2 "Price: 1.25 (up 3%)!"     # -> Price: 1\\.25 \\(up 3%\\)\\!
  python tg_format.py escape --mode html "a < b & c"
  python tg_format.py length "Rocket 🚀"                            # UTF-16 units vs limits
  python tg_format.py length --file report.txt
  python tg_format.py split --limit 4096 --mode md2 --file report.txt
  python tg_format.py --self-test

Text comes from the argument, from --file PATH, or from stdin with "-" (read as
UTF-8). `length` measures the text you give it: pass plain (visible) text,
since Telegram's limits apply after markup is parsed.

Escaping rules (Bot API "Formatting options"):
  md2 text      escape _ * [ ] ( ) ~ ` > # + - = | { } . ! and the backslash itself
  md2 code/pre  escape only ` and the backslash      (--context code)
  md2 link URL  escape only ) and the backslash      (--context url; also custom emoji ids)
  html          escape & < > " as &amp; &lt; &gt; &quot; (safe in text and in attribute values)
`split` cuts the visible text first and escapes each chunk afterwards. It prefers
paragraph, line, then word breaks, keeps indentation, and never cuts inside a
character: surrogate pairs, emoji ZWJ sequences, skin tones, flags, variation
selectors and combining accents stay whole.
"""

from __future__ import annotations

import argparse
import sys
import unicodedata

MD2_TEXT = set("_*[]()~`>#+-=|{}.!\\")
MD2_CODE = set("`\\")
MD2_URL = set(")\\")
LIMITS = {"message": 4096, "caption": 1024}
ZWJ = "‍"


def utf16_len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def escape(s: str, mode: str = "md2", context: str = "text") -> str:
    if mode == "html":
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    chars = {"text": MD2_TEXT, "code": MD2_CODE, "url": MD2_URL}[context]
    return "".join("\\" + c if c in chars else c for c in s)


def _is_ri(c: str) -> bool:                      # regional indicator (flag halves)
    return 0x1F1E6 <= ord(c) <= 0x1F1FF


def _extends(c: str) -> bool:                    # joins the previous character into one visible symbol
    o = ord(c)
    return (c == ZWJ or unicodedata.combining(c) != 0 or 0xFE00 <= o <= 0xFE0F or 0x1F3FB <= o <= 0x1F3FF
            or 0xE0020 <= o <= 0xE007F or unicodedata.category(c) in ("Mn", "Me"))


def _safe(s: str, i: int) -> int:
    """Move a cut position back until it does not split a visible character."""
    j = i
    while 0 < j < len(s):
        if _extends(s[j]) or s[j - 1] == ZWJ:
            j -= 1
            continue
        if _is_ri(s[j]) and _is_ri(s[j - 1]):
            run, k = 0, j
            while k > 0 and _is_ri(s[k - 1]):
                run, k = run + 1, k - 1
            if run % 2 == 1:                     # odd number of indicators before: we are inside a flag
                j -= 1
                continue
        break
    return j if j > 0 else i                     # one symbol longer than the limit: fall back to a hard cut


def _cut(s: str, limit: int) -> int:
    """Largest index i such that utf16_len(s[:i]) <= limit (str indexes code points, so pairs stay whole)."""
    units = 0
    for i, ch in enumerate(s):
        w = 2 if ord(ch) > 0xFFFF else 1
        if units + w > limit:
            return i
        units += w
    return len(s)


def split(text: str, limit: int = 4096) -> list[str]:
    """Split visible text into chunks of at most `limit` UTF-16 units, at the nicest break available."""
    if limit < 2:
        raise ValueError("limit must be at least 2")
    text = text.replace("\r\n", "\n")
    out, rest = [], text
    while utf16_len(rest) > limit:
        hard = _cut(rest, limit)
        window = rest[:hard]
        body = len(window) - len(window.lstrip())  # ignore leading whitespace when looking for a break
        chunk, nxt = None, None
        for sep in ("\n\n", "\n", " "):
            k = window.rfind(sep)
            if k > body + (hard - body) // 4:      # avoid tiny chunks
                chunk, nxt = rest[:k], rest[k + len(sep):]
                break
        if chunk is None:
            k = _safe(rest, hard)
            chunk, nxt = rest[:k], rest[k:]
        if chunk.strip():
            out.append(chunk)
        rest = nxt
    if rest.strip():
        out.append(rest)
    return out


def _self_test() -> None:
    assert escape("Price: 1.25 (up 3%)!") == "Price: 1\\.25 \\(up 3%\\)\\!"
    assert escape("a_b*c[d]~e`f>g#h+i-j=k|l{m}n.o!p\\q") == \
        "a\\_b\\*c\\[d\\]\\~e\\`f\\>g\\#h\\+i\\-j\\=k\\|l\\{m\\}n\\.o\\!p\\\\q"
    assert escape("x = `y` \\ z.", context="code") == "x = \\`y\\` \\\\ z."
    assert escape("https://e.com/a_(b)", context="url") == "https://e.com/a_(b\\)"
    assert escape('a < b & c > "d"', mode="html") == "a &lt; b &amp; c &gt; &quot;d&quot;"
    assert utf16_len("Rocket 🚀") == 9 and utf16_len("é") == 1 and utf16_len("👍🏽") == 4
    s = "🚀" * 10
    parts = split(s, 5)
    assert all(utf16_len(p) <= 5 for p in parts) and "".join(parts) == s, parts
    # visible characters made of several code points are never cut
    for unit, lim in (("👨‍👩‍👧", 9), ("🇮🇳", 5), ("👍🏽", 5), ("é", 3), ("❤️", 3)):
        txt = unit * 5
        ch = split(txt, lim)
        assert "".join(ch) == txt and all(c.startswith(unit) or c == unit for c in ch), (unit, ch)
        assert all(utf16_len(c) <= lim for c in ch), (unit, ch)
    text = ("Line one is here.\n" * 300) + "tail"
    chunks = split(text, 4096)
    assert all(utf16_len(c) <= 4096 for c in chunks) and len(chunks) == 2
    assert "\n".join(chunks) == text
    code = "x" * 8 + "\n    indented line"
    assert split(code, 10)[:2] == ["xxxxxxxx", "    indent"], split(code, 10)   # indentation kept
    words = "word " * 2000
    assert all(utf16_len(c) <= 1024 for c in split(words, 1024))
    assert split("   hello world   ", 9) == ["   hello", "world   "], split("   hello world   ", 9)
    assert split("short") == ["short"] and split("") == [] and split("a\r\nb", 4096) == ["a\nb"]
    print("tg_format self-test passed")


def get_text(a) -> str:
    if a.file:
        with open(a.file, encoding="utf-8") as fh:
            return fh.read()
    if a.text is None:
        raise ValueError("give the text, --file PATH, or - for stdin")
    if a.text == "-":
        return sys.stdin.buffer.read().decode("utf-8")
    return a.text


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Telegram text escaping, length and splitting")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    e = sub.add_parser("escape")
    e.add_argument("--mode", choices=["md2", "html"], default="md2")
    e.add_argument("--context", choices=["text", "code", "url"], default="text", help="MarkdownV2 context")
    ln = sub.add_parser("length")
    sp = sub.add_parser("split")
    sp.add_argument("--limit", type=int, default=4096, help="4096 for messages, 1024 for captions")
    sp.add_argument("--mode", choices=["none", "md2", "html"], default="none", help="escape each chunk after splitting")
    for p in (e, ln, sp):
        p.add_argument("text", nargs="?", help="the text itself, or - for stdin")
        p.add_argument("--file", help="read the text from this UTF-8 file")
    a = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):          # emoji on Windows consoles with a legacy code page
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if a.self_test:
        _self_test()
        return 0
    if not a.cmd:
        ap.print_help()
        return 2
    try:
        if a.text is not None and a.file:
            raise ValueError("give either text or --file, not both")
        text = get_text(a)
        if a.cmd == "escape":
            if a.mode == "html" and a.context != "text":
                raise ValueError("--context applies to MarkdownV2 only")
            sys.stdout.write(escape(text, a.mode, a.context) + ("\n" if not text.endswith("\n") else ""))
        elif a.cmd == "length":
            n = utf16_len(text)
            print(f"{n} UTF-16 units ({len(text)} characters): "
                  + ", ".join(f"{k} limit {v} {'OK' if n <= v else 'TOO LONG'}" for k, v in LIMITS.items()))
        else:
            if not 2 <= a.limit <= 4096:
                raise ValueError("--limit must be 2..4096")
            chunks = split(text, a.limit)
            for i, c in enumerate(chunks, 1):
                out = c if a.mode == "none" else escape(c, a.mode)
                print(f"----- chunk {i}/{len(chunks)}: {utf16_len(c)} visible units -----")
                print(out)
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
