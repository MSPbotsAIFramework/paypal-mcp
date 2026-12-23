"""Per-tool wording for the generated PayPal tools."""

EFFECTS = {'paypal_authorizations_capture': 'Charges the buyer and moves money to the merchant for an authorized payment. It cannot be '
                                  'undone; the only way back is a refund.',
 'paypal_authorizations_reauthorize': "Places a new hold on the buyer's funds and extends the authorization. It cannot be undone "
                                      'except by voiding the authorization.',
 'paypal_authorizations_void': "Cancels the authorization and releases the hold on the buyer's funds. It cannot be undone; a new "
                               'authorization is needed to hold funds again.',
 'paypal_captures_refund_full': 'Returns money to the buyer from the merchant balance (full or partial). A refund cannot be '
                                'undone or cancelled once issued. Old equivalent: paypal_refund_capture.'}

PAGING_PARAMS = (("page_size", "page"),)
