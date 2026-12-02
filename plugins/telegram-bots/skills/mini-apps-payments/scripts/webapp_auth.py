#!/usr/bin/env python3
"""Validate Telegram Mini App initData and Login Widget data on your server.

Part of claude-telegram-bot-skills by Viprasol Tech Private Limited.

Never trust the user id a Mini App sends you: verify the hash Telegram put in
initData with your bot token first, then check it is recent.

  python webapp_auth.py initdata "query_id=...&user=%7B...%7D&auth_date=...&hash=..." --max-age 3600
  python webapp_auth.py login "id=...&first_name=...&auth_date=...&hash=..."
  python webapp_auth.py --self-test

The bot token is read from the TELEGRAM_BOT_TOKEN environment variable (never
pass it on the command line: it would land in shell history and process lists).

Algorithms (core.telegram.org):
  Mini App      data_check_string = sorted "key=value" pairs except hash, joined by "\\n"
                secret_key = HMAC_SHA256(key="WebAppData", message=bot_token)
                hash       = hex(HMAC_SHA256(key=secret_key, message=data_check_string))
  Login Widget  secret_key = SHA256(bot_token); hash = hex(HMAC_SHA256(key=secret_key, data_check_string))
Blank values (e.g. `start_param=`) are kept, as the docs say "all received fields";
aiogram's check_webapp_signature drops them, so the two can disagree on such data.
Exit codes: 0 valid, 1 invalid or expired, 2 input error.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import sys
import time
from urllib.parse import parse_qsl

HEX64 = re.compile(r"[0-9a-fA-F]{64}")


def parse(raw: str) -> dict[str, str]:
    pairs = parse_qsl(raw.strip(), keep_blank_values=True, strict_parsing=True)
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate keys in the data")
    data = dict(pairs)
    if "hash" not in data:
        raise ValueError("no hash field")
    return data


def check_string(data: dict[str, str]) -> str:
    # the third-party `signature` field is part of the string for HMAC validation; only `hash` is excluded
    return "\n".join(f"{k}={data[k]}" for k in sorted(data) if k != "hash")


def webapp_hash(data: dict[str, str], token: str) -> str:
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    return hmac.new(secret, check_string(data).encode(), hashlib.sha256).hexdigest()


def login_hash(data: dict[str, str], token: str) -> str:
    secret = hashlib.sha256(token.encode()).digest()
    return hmac.new(secret, check_string(data).encode(), hashlib.sha256).hexdigest()


def verify(raw: str, token: str, kind: str = "initdata", max_age: int = 3600, now: float | None = None) -> dict:
    """Return the parsed fields (with `user` decoded) if valid; raise ValueError explaining why not."""
    data = parse(raw)
    if not HEX64.fullmatch(data["hash"]):
        raise ValueError("hash is not 64 hex characters")
    expected = webapp_hash(data, token) if kind == "initdata" else login_hash(data, token)
    if not hmac.compare_digest(expected.encode(), data["hash"].lower().encode()):
        raise ValueError("hash mismatch: data was altered, or it was signed for a different bot token")
    try:
        auth_date = int(data["auth_date"])
    except (KeyError, ValueError) as exc:
        raise ValueError("missing or bad auth_date") from exc
    age = (time.time() if now is None else now) - auth_date
    if age < -60:
        raise ValueError(f"auth_date is {-age:.0f} s in the future: check the server clock")
    if max_age and age > max_age:
        raise ValueError(f"data is {age:.0f} s old (max {max_age} s): ask the client to reopen the app")
    out = dict(data)
    if "user" in out:
        try:
            out["user"] = json.loads(out["user"])
        except json.JSONDecodeError as exc:
            raise ValueError("user field is not JSON") from exc
        if not isinstance(out["user"], dict):
            raise ValueError("user field is not a JSON object")
    return out


def _sign(fields: dict[str, str], token: str, kind: str) -> str:
    from urllib.parse import urlencode
    h = webapp_hash(fields, token) if kind == "initdata" else login_hash(fields, token)
    return urlencode({**fields, "hash": h})


def _self_test() -> None:
    token = "123456:TEST-token-not-real"
    now = 1_765_000_000
    user = json.dumps({"id": 42, "first_name": "Ada", "username": "ada"}, separators=(",", ":"))
    raw = _sign({"query_id": "AAH", "user": user, "auth_date": str(now - 10)}, token, "initdata")
    ok = verify(raw, token, now=now)
    assert ok["user"]["id"] == 42 and ok["auth_date"] == str(now - 10)
    # the order of HMAC key and message matters: the reversed construction must not validate
    data = parse(raw)
    wrong = hmac.new(hmac.new(token.encode(), b"WebAppData", hashlib.sha256).digest(),
                     check_string(data).encode(), hashlib.sha256).hexdigest()
    assert wrong != data["hash"]
    for bad, why in ((raw.replace("Ada", "Eve"), "hash mismatch"),
                     (raw, "old")):
        try:
            verify(bad, token, now=now + (0 if why != "old" else 7200), max_age=3600)
        except ValueError as exc:
            assert why in str(exc), exc
            continue
        raise AssertionError(f"accepted: {why}")
    try:
        verify(raw, "999:other-bot", now=now)
    except ValueError:
        pass
    else:
        raise AssertionError("other bot's token accepted")
    login = _sign({"id": "42", "first_name": "Ada", "auth_date": str(now)}, token, "login")
    assert verify(login, token, "login", now=now)["id"] == "42"
    try:
        verify(login, token, "initdata", now=now)        # login data is not Mini App data
    except ValueError:
        pass
    else:
        raise AssertionError("login hash accepted as initData")
    for bad_hash in ("%C3%A9", "zz", "a" * 63):
        try:
            verify(f"auth_date={now}&hash={bad_hash}", token, now=now)
        except ValueError:
            continue
        raise AssertionError(f"bad hash accepted: {bad_hash}")
    odd = _sign({"user": "5", "auth_date": str(now)}, token, "initdata")
    try:
        verify(odd, token, now=now)
    except ValueError as exc:
        assert "JSON object" in str(exc)
    else:
        raise AssertionError("non-object user accepted")
    for bad in ("user=1&user=2&hash=ab", "auth_date=1", "", "%%%"):
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError(f"bad input accepted: {bad!r}")
    print("webapp_auth self-test passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate Telegram Mini App initData or Login Widget data")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("kind", nargs="?", choices=["initdata", "login"])
    ap.add_argument("data", nargs="?", help="the raw query string (initData) or - for stdin")
    ap.add_argument("--max-age", type=int, default=3600, help="seconds; 0 disables the freshness check")
    a = ap.parse_args(argv)
    if a.self_test:
        _self_test()
        return 0
    if not a.kind or not a.data:
        ap.print_help()
        return 2
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("error: set TELEGRAM_BOT_TOKEN in the environment", file=sys.stderr)
        return 2
    if a.max_age < 0:
        print("error: --max-age must be >= 0", file=sys.stderr)
        return 2
    raw = sys.stdin.read() if a.data == "-" else a.data
    try:
        data = parse(raw)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    try:
        fields = verify(raw, token, a.kind, a.max_age)
    except ValueError as exc:
        print(f"INVALID: {exc}")
        return 1
    who = fields.get("user", {}) if a.kind == "initdata" else fields
    print(f"VALID: user id {who.get('id')} ({who.get('username') or who.get('first_name', '')}), "
          f"auth_date {data['auth_date']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
