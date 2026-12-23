"""Per-tool wording for the vault tools (read by generated.py through _hook)."""
EFFECTS = {
    "paypal_payment_tokens_create": "Effect: saves a payment source in the customer's vault and returns a reusable payment token id. "
                                    "Undo with paypal_payment_tokens_delete (the token itself is not recoverable once deleted).",
    "paypal_payment_tokens_delete": "Effect: permanently deletes the vault payment token; the saved payment source can no longer be charged. "
                                    "Not recoverable: the customer must save the payment source again to get a new token.",
    "paypal_setup_tokens_create": "Effect: creates a temporary setup token for a payment source. It cannot be deleted through the API; "
                                  "it expires unused, and it is exchanged for a payment token when the customer approves it.",
}
PAGING_PARAMS = (("page_size", "page"),)
