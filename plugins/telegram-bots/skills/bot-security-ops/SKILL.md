---
name: bot-security-ops
description: Run a Telegram bot safely in production - keeping the token out of code and logs, verifying the webhook secret_token header, authorising admin commands by user id (not username), treating callback data and user input as untrusted, Telegram's Bot Platform Developer Terms (privacy policy, data minimisation, encryption at rest, breach notification, no spam, no training datasets), deployment with one update consumer per token, health checks and alerts, and patterns for alert and signal bots (trading alerts, monitoring) that do not get the bot banned. Use when someone deploys or audits a Telegram bot, adds admin features, stores user data, or builds a notification bot.
---

# Bot security and operations

Most Telegram bot incidents are a leaked token, an admin command anyone can
run, or a bot that spams and gets reported. Facts checked 2 December 2026
against core.telegram.org and Telegram's Bot Platform Developer Terms;
sources in `reference.md`.

## Secrets

- Token in an environment variable or secret manager; `.gitignore` your
  `.env`; rotate with `/revoke` in BotFather if it ever appears in a repo,
  log, screenshot or chat.
- The token is part of every API URL: configure HTTP clients and error
  trackers not to log URLs, or scrub `bot\d+:[A-Za-z0-9_-]+`.
- aiogram before 3.33 could leak the token in network error messages:
  upgrade.

## Webhook endpoint

- Set `secret_token` in `setWebhook` and reject any request whose
  `X-Telegram-Bot-Api-Secret-Token` header does not match (constant-time
  comparison). Without it, anyone who learns the URL can send fake updates.
- Use an unguessable path as well, HTTPS only, ports 443/80/88/8443.
- Answer 200 quickly; process asynchronously; deduplicate by `update_id`.

## Authorisation

- Identify admins by numeric `user.id` from your own allow-list, never by
  username (usernames change and can be taken over).
- In groups, check `getChatMember` status before admin actions, and remember
  privacy mode limits what the bot sees (`bot-api-basics`).
- `callback_data` and Mini App data come from the client: re-check
  permissions on every callback and validate initData (`mini-apps-payments`).
- Treat every message as untrusted input: escape it before formatting
  (`messages-formatting`), never pass it to a shell, SQL query or an LLM tool
  with side effects without validation.

## Telegram's developer terms (key duties)

- An accessible **privacy policy** (Telegram's standard policy applies by
  default, but you need your own if you use data beyond it).
- Collect only the data the bot needs; do not build datasets or train
  machine-learning models on user data.
- Encrypt stored user data at rest with keys kept separately; notify users of
  breaches.
- Perform the documented checks on Login Widget and Mini App data.
- No spam or unsolicited messages; handle payment disputes via `/paysupport`.

## Deployment

- Exactly one consumer of updates per token (one poller, or one webhook
  endpoint with any number of workers behind it).
- Health check: call `getMe` on start-up; alert if `getWebhookInfo` shows a
  growing `pending_update_count` or a `last_error_message`.
- Run under a supervisor (systemd, Docker restart policy), log to files you
  rotate, keep the token out of the process list (environment, not argv).
- Graceful shutdown: stop accepting updates, finish in-flight handlers, then
  exit, so Telegram does not resend half-processed updates.

## Alert and signal bots

Bots that push trading signals, monitoring alerts or price notifications:

- Users opt in (`/start`) and can opt out (`/stop`); never message people who
  have not started the bot.
- Batch: one message per chat per interval with the latest state, not one
  per event (`rate-limits-broadcasts`).
- Put the instrument, the time with its time zone, and the source in every
  alert; mark test alerts clearly.
- For trading content: say it is not investment advice, and never accept
  payment for signals outside Telegram's payment rules.
