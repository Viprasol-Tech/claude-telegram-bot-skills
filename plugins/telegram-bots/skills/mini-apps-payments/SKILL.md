---
name: mini-apps-payments
description: Build Telegram Mini Apps and take payments correctly - validating initData on the server (HMAC with the WebAppData key, auth_date freshness, the Ed25519 signature for third parties), never trusting initDataUnsafe, cross-origin hardening, the new Log In With Telegram (OpenID Connect) vs the legacy Login Widget, Telegram Stars (XTR) as the required currency for digital goods, invoices, answering pre_checkout_query within 10 seconds, delivering after successful_payment, refunds, 30-day Star subscriptions, /paysupport, and how Stars turn into money. Includes a tested initData and Login Widget validator. Use when someone builds a Mini App backend, adds payments or subscriptions to a bot, or debugs a hash mismatch.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/webapp_auth.py *)
---

# Mini Apps and payments

A Mini App is a web page opened inside Telegram; anything it sends your
server can be forged unless you verify it. Payments for digital goods must use
Telegram Stars. Facts checked 2 December 2026 against core.telegram.org;
sources in `reference.md`.

## Tool

Set `TELEGRAM_BOT_TOKEN` in your own shell or secret manager **before**
starting Claude Code; never paste the token into the chat or a command.

```bash
python ${CLAUDE_SKILL_DIR}/scripts/webapp_auth.py initdata "$INIT_DATA" --max-age 3600
python ${CLAUDE_SKILL_DIR}/scripts/webapp_auth.py login "$LOGIN_QUERY"
```

It checks the hash with the right algorithm for Mini App data or legacy Login
Widget data, checks `auth_date` freshness, and prints the verified user id.
The algorithm was cross-checked against aiogram 3.34's validator (aiogram drops
fields with blank values such as `start_param=`; the tool keeps them, as the
docs say "all received fields").

## Validating initData (server side)

1. The Mini App sends `Telegram.WebApp.initData` (the raw query string) to
   your backend with each request. **Never** trust `initDataUnsafe` or a user
   id the page sends separately.
2. Build the data-check-string: every field except `hash`, sorted by key,
   `key=value` joined with `\n` (values URL-decoded).
3. `secret_key = HMAC_SHA256(key="WebAppData", message=bot_token)` (the
   constant is the **key**: swapping them is the classic bug).
4. Compare `hex(HMAC_SHA256(key=secret_key, message=data_check_string))` with
   `hash` in constant time.
5. Reject old data (`auth_date` older than your session lifetime) and only
   then use `user.id`.

**Third parties** (services that do not hold the bot token) verify the
`signature` field instead: Ed25519 over `"<bot_id>:WebAppData\n"` plus the
sorted fields without `hash` and `signature`, with Telegram's published public
key (production `e7bf03a2fa4602af4580703d88dda5bb59f32ed8b02a56c187fe7d34caed242d`).

Since Bot API 10.2, cross-origin Mini App method calls are blocked by default
(from 20 July 2026); opt out in BotFather only if you need it.

## Logging users in on a website

- **Log In With Telegram** (current): OpenID Connect, Authorization Code with
  PKCE (S256), client ID and secret from BotFather; verify the `id_token` JWT
  against Telegram's JWKS. Use a maintained OIDC library.
- **Legacy Login Widget**: `secret_key = SHA256(bot_token)` (not the
  WebAppData construction), then the same HMAC check; still validate
  `auth_date`.

## Payments with Telegram Stars

| Step | Rule |
|---|---|
| Currency | digital goods and services must use **Stars**, currency `XTR` |
| Invoice | `sendInvoice` / `createInvoiceLink` with `provider_token=""` and exactly one price item |
| Pre-checkout | answer `pre_checkout_query` **within 10 seconds** (`ok=True`, or `ok=False` with a reason); otherwise the payment is cancelled |
| Delivery | deliver only after `successful_payment`; store `telegram_payment_charge_id` and make delivery idempotent |
| Refund | `refundStarPayment(user_id, telegram_payment_charge_id)` |
| Subscriptions | `createInvoiceLink` with `subscription_period=2592000` (30 days), up to 10,000 Stars; `editUserStarSubscription` cancels or re-enables renewal |
| Support | the bot must handle `/paysupport` |

Keep the pre-checkout handler cheap: check stock and the user, answer, and
do anything slow after `successful_payment`.

## Stars to money

Developers receive rewards for Stars spent in their bots (0.013 USD per Star
per Telegram's developer terms), withdrawn through Fragment; Stars may be
unavailable for up to 21 days after receipt. Physical goods can still use
third-party payment providers with a provider token.
