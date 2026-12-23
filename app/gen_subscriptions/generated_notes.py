"""Per-tool wording for the subscription tools (read by generated.py through _hook)."""
EFFECTS = {
    "paypal_plans_create": "Effect: creates a new billing plan (not deletable through the API; set it INACTIVE with paypal_plans_deactivate).",
    "paypal_plans_patch": "Effect: changes the listed plan fields. Undo by patching the old values back.",
    "paypal_plans_activate": "Effect: sets the plan ACTIVE so it can be used for new subscriptions. Undo with paypal_plans_deactivate.",
    "paypal_plans_deactivate": "Effect: sets the plan INACTIVE; no new subscriptions can use it, existing ones continue. Undo with paypal_plans_activate.",
    "paypal_plans_update_pricing_schemes": "Effect: replaces the price of billing cycles; subscribers are charged the new price from the next cycle and PayPal may notify them. "
                                           "Undo by sending the old prices again, but amounts already charged are not reversed.",
    "paypal_subscriptions_create": "Effect: creates a subscription that starts billing once the subscriber approves it. "
                                   "Undo with paypal_subscriptions_cancel; payments already taken must be refunded separately.",
    "paypal_subscriptions_patch": "Effect: changes the listed subscription fields. Undo by patching the old values back; completed cycles cannot be changed.",
    "paypal_subscriptions_revise": "Effect: changes plan, quantity or shipping of the subscription after the subscriber approves it; later charges change. "
                                   "Undo by revising back (needs approval again).",
    "paypal_subscriptions_suspend": "Effect: stops billing until activated. Can be undone with paypal_subscriptions_activate.",
    "paypal_subscriptions_cancel": "Effect: ends the subscription permanently and stops all future billing. Not recoverable: a cancelled subscription cannot be activated; create a new one.",
    "paypal_subscriptions_activate": "Effect: resumes a suspended subscription; billing continues and an outstanding balance may be charged. Undo with paypal_subscriptions_suspend.",
    "paypal_subscriptions_capture": "Effect: charges the subscriber the given amount now (real money movement). Not undoable here; a refund must be made on the payment.",
}
PAGING_PARAMS = (("page_size", "page"),)
