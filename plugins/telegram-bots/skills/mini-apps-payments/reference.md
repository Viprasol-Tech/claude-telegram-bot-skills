# Sources (checked 2 December 2026)

- Validating Mini App data (HMAC with WebAppData; third-party Ed25519 signature and public keys): https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
- Log In With Telegram (OpenID Connect): https://core.telegram.org/widgets/login
- Legacy Login Widget (SHA256 of the token): https://core.telegram.org/widgets/login-legacy
- Telegram Stars payments: https://core.telegram.org/bots/payments-stars
- sendInvoice, createInvoiceLink, answerPreCheckoutQuery (10 seconds), refundStarPayment: https://core.telegram.org/bots/api#payments
- Bot Platform Developer Terms (rewards per Star, 21-day hold, /paysupport): https://telegram.org/tos/bot-developers
- Bot API 10.2 cross-origin Mini App hardening: https://core.telegram.org/bots/api-changelog

webapp_auth.py was cross-checked against aiogram 3.34's check_webapp_signature
and check_signature. The HMAC data-check-string uses "all received fields"
except `hash`, so `signature` is included (aiogram does the same).
