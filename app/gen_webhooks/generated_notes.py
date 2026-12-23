"""Per-tool wording for the webhook tools (read by generated.py through _hook)."""
EFFECTS = {
    "paypal_webhooks_post": "Effect: registers a new webhook; PayPal starts sending the chosen events to that URL. Undo with paypal_webhooks_delete.",
    "paypal_webhooks_update": "Effect: replaces the listener URL or event types of the webhook; events go to the new settings at once. Undo by replacing with the old values.",
    "paypal_webhooks_delete": "Effect: deletes the webhook and its event subscriptions; events stop being sent. Not recoverable: create a new webhook (new id) to restore it.",
    "paypal_webhooks_lookup_post": "Effect: creates a webhook lookup for the account. Undo with paypal_webhooks_lookup_delete.",
    "paypal_webhooks_lookup_delete": "Effect: deletes the webhook lookup; events of that account stop going to the app. Recreate with paypal_webhooks_lookup_post.",
    "paypal_webhooks_events_resend": "Effect: sends the past event again to the listener URLs of webhooks; listeners may process it twice. Cannot be undone.",
    "paypal_simulate_event_post": "Effect: sends a sample (fake) event to a webhook URL; the listener receives it like a real one and may act on it. Cannot be undone.",
}
PAGING_PARAMS = (("page_size", "end_time"),)
