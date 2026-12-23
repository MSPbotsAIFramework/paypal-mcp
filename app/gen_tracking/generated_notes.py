"""Per-tool wording for the shipment tracking tools (read by generated.py through _hook)."""
EFFECTS = {
    "paypal_trackers_batch_post": "Effect: adds tracking numbers to PayPal transactions; the buyers may be notified. Undo by setting status CANCELLED with paypal_trackers_put.",
    "paypal_trackers_post": "Effect: adds a tracking number to a PayPal transaction; the buyer may be notified. Undo by setting status CANCELLED with paypal_trackers_put.",
    "paypal_trackers_put": "Effect: changes the tracker, or cancels it with status CANCELLED. Fields can be set back; a cancelled tracker is not deleted but cannot be used.",
}
