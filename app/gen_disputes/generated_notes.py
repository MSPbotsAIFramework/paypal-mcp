"""Per-tool wording for the dispute tools (read by generated.py through _hook)."""
EFFECTS = {
    "paypal_disputes_patch": "Effect: changes the dispute's fields (for example the buyer-facing reason or notes) as given by the JSON Patch. Not undone by a tool; patch again to change it back.",
    "paypal_disputes_adjudicate": "Effect: settles the dispute in favour of either party (sandbox only per PayPal); money moves accordingly. Cannot be undone.",
    "paypal_disputes_require_evidence": "Effect: moves the dispute from UNDER_REVIEW to waiting for evidence (sandbox only per PayPal). Cannot be withdrawn through the API.",
    "paypal_disputes_escalate": "Effect: escalates the dispute to a PayPal claim and notifies the other party. Cannot be undone.",
    "paypal_disputes_make_offer": "Effect: sends a refund/resolution offer to the buyer. The buyer may accept it, which refunds money; the offer cannot be withdrawn through the API.",
    "paypal_disputes_accept_offer": "Effect: accepts the offer made in the dispute and closes it; money moves as the offer states. Cannot be undone.",
    "paypal_disputes_deny_offer": "Effect: rejects the pending offer; the dispute stays open or is escalated. Cannot be undone.",
}
