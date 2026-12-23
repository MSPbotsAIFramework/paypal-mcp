"""Per-tool wording for the generated PayPal tools."""

EFFECTS = {'paypal_payouts_item_cancel': 'Cancels an UNCLAIMED payout item and returns the funds to the sender. It cannot be undone; the '
                               'payout would have to be sent again.',
 'paypal_payouts_post': 'Sends real money from the PayPal balance to every recipient in the batch. A payout cannot be recalled '
                        'once processed; only items still UNCLAIMED can be cancelled with paypal_payouts_item_cancel.'}

PAGING_PARAMS = (("page_size", "page"),)
