"""Per-tool wording for the generated PayPal tools."""

EFFECTS = {'paypal_invoices_cancel': 'Cancels a sent invoice so it can no longer be paid, and may email a cancellation notice. A cancelled '
                           'invoice cannot be reopened.',
 'paypal_invoices_create': 'Creates a new DRAFT invoice; nothing is sent to the customer. It can be removed with '
                           'paypal_invoices_delete while it is still a draft.',
 'paypal_invoices_delete': 'Permanently deletes a draft or scheduled invoice; it cannot be recovered, but its invoice number can '
                           'be reused. Sent invoices cannot be deleted.',
 'paypal_invoices_payments': 'Records an external payment on the invoice, changing it to PAID or PARTIALLY_PAID. It can be '
                             'undone with paypal_invoices_payments_delete (external payments only).',
 'paypal_invoices_payments_delete': 'Removes an external payment record from the invoice and recalculates its status. The record '
                                    'is not recoverable; it can be recorded again with paypal_invoices_payments.',
 'paypal_invoices_refunds': 'Records an external refund on the invoice, changing it to REFUNDED or PARTIALLY_REFUNDED. No money '
                            'moves in PayPal. It can be undone with paypal_invoices_refunds_delete.',
 'paypal_invoices_refunds_delete': 'Removes an external refund record from the invoice and recalculates its status. The record '
                                   'is not recoverable; it can be recorded again with paypal_invoices_refunds.',
 'paypal_invoices_remind': 'Emails a reminder about the invoice to the payer; the email cannot be recalled and at most 2 '
                           'reminders per day are allowed.',
 'paypal_invoices_send': 'Emails the invoice to the customer (or schedules it) and makes it payable; the email cannot be '
                         'recalled. The invoice can be cancelled afterwards but the notification stays sent. Old equivalent: '
                         'paypal_send_invoice.',
 'paypal_invoices_update': 'Overwrites the whole invoice with the body; fields left out are removed and the previous version '
                           'cannot be restored. May email the recipient when send_to_recipient is true.',
 'paypal_templates_create': 'Creates a new invoice template (limit 50); it can be removed with paypal_templates_delete.',
 'paypal_templates_delete': 'Permanently deletes the template; it cannot be recovered. Invoices already created from it are not '
                            'affected.',
 'paypal_templates_update': 'Overwrites the whole template with the body; the previous version cannot be restored.'}

PAGING_PARAMS = (("page_size", "page"),)
