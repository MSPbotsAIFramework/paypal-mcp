"""Per-tool wording for the generated PayPal tools."""

EFFECTS = {'paypal_orders_authorize': "Places a hold on the buyer's funds for the order; no money is paid out yet. It can be undone by "
                            'voiding the authorization (paypal_authorizations_void) before it is captured.',
 'paypal_orders_capture_full': 'Charges the buyer and moves money to the merchant account. It cannot be undone; the only way '
                               'back is a refund with paypal_captures_refund_full. Old equivalent: paypal_capture_order.',
 'paypal_orders_confirm': "Attaches a payment source to the order and confirms the payer's intent, moving it toward APPROVED; "
                          'the confirmation cannot be withdrawn.',
 'paypal_orders_create': 'Creates a new order in CREATED status; no money moves until it is approved and captured or authorized. '
                         'An unapproved order expires on its own and cannot be deleted. Old equivalent: paypal_create_order.',
 'paypal_orders_patch': 'Changes the amount, items or shipping of an existing order; the previous values are overwritten and the '
                        'change cannot be undone except by patching again while the order is still open.',
 'paypal_orders_track_create': 'Adds a tracking record to the order and may notify the payer by email. The record can be '
                               'cancelled with paypal_orders_trackers_patch but a sent notification cannot be recalled.',
 'paypal_orders_trackers_patch': 'Changes or cancels the tracking record of the order. A cancelled tracker cannot be '
                                 'reactivated; replaced item lists are overwritten.'}

PAGING_PARAMS = (("page_size", "page"),)
