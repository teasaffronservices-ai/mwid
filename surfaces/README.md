# surfaces

Filled during the build (see BUILD_BOARD.md) or by the founder's company as it runs.

## Notifications

Define a private YAML mapping keyed by route name. Set `channel` and the
fields below for each named route. There is no default route. Values ending
in `_env` are environment variable names. Keep webhook URLs and tokens out
of the configuration file and ledger.

| Channel | Route fields |
|---|---|
| smtp | host, from, to, optional port and tls (implicit or starttls), username and password_env if authenticated |
| ntfy | url (HTTPS server publish URL), topic, optional token_env |
| webhook | url_env for a receiver expecting title, message and approval_url JSON fields |
| slack | url_env for the approved incoming webhook |
| discord | url_env for the approved webhook |
| whatsapp | api_version, phone_number_id, to, token_env |
| telegram | chat_id, token_env |
| sms | account_sid, from, to, token_env for Twilio |

After authorising the exact route, recipient and content, run
`python surfaces/notify.py --config /path/to/private.yaml --route founder --title "Approval requested" --send < approved-message.txt`.
Use `--approval-url` for a trusted HTTPS review page that authenticates the
founder and requires confirmation. A link preview or visit must never
approve an action. Use private destinations. An API caller can use
`send_notification(route, title, message, approval_url=None)` after applying
the same authorisation checks. On timeout or failure, reconcile provider
status before retrying. Transport acceptance is distinct from final delivery.

Use the WhatsApp text adapter only where the provider permits free-form
messages. Confirm opt-in, applicable provider and India requirements, and
fees before using WhatsApp or SMS. Country requirements and live account
capabilities remain a verification gap. No live messages were sent during
implementation.

- Python SMTP client: https://docs.python.org/3/library/smtplib.html (checked 2026-11-20)
- ntfy publishing: https://docs.ntfy.sh/publish/ (checked 2026-11-20)
- Slack incoming webhooks: https://api.slack.com/messaging/webhooks (checked 2026-11-20)
- Discord webhook resource: https://discord.com/developers/docs/resources/webhook (checked 2026-11-20)
- WhatsApp message API: https://developers.facebook.com/docs/whatsapp/cloud-api/reference/messages (checked 2026-11-20)
- Telegram Bot API: https://core.telegram.org/bots/api#sendmessage (checked 2026-11-20)
- Twilio message resource: https://www.twilio.com/docs/messaging/api/message-resource (checked 2026-11-20)
