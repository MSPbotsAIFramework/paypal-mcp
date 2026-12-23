"""Generated from the vendor OpenAPI spec by t725 gen_tools.py; summaries and descriptions reviewed against the public spec."""
SPEC_VERSION = '3.4'
OPS = [{'name': 'paypal_payment_tokens_create',
  'method': 'POST',
  'path': '/v3/vault/payment-tokens',
  'cls': 'high_risk',
  'summary': 'Returns a password / secret in plain text: the vault payment token id it creates. Saves a payment source (card, PayPal or '
             'Venmo account, etc.) for a customer so it can be charged later; the token id can be used to take payments, so '
             'treat it as a credential.',
  'params': [{'py': 'pay_pal_request_id',
              'wire': 'PayPal-Request-Id',
              'loc': 'header',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Optional idempotency key (a unique string per request); PayPal remembers it for about 3 hours so a '
                      'repeated request is not run twice.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: `payment_source` (required; exactly one of card, paypal, venmo, apple_pay, ... with the details '
                   'or a `vault_id`/setup token id to convert) and optional `customer` (e.g. `{"merchant_customer_id": "..."}`).',
           'ct': 'application/json'},
  'oid': 'payment-tokens.create'},
 {'name': 'paypal_customer_payment_tokens_get',
  'method': 'GET',
  'path': '/v3/vault/payment-tokens',
  'cls': 'restricted_read',
  'summary': 'Returns a password / secret in plain text: the vault payment token ids of one customer. Lists the payment sources saved for '
             'the customer, 5 per page at most (PayPal limit); to get the next page call again with page=2, 3, ... (page 10 at '
             'most) and the same customer_id.',
  'params': [{'py': 'customer_id',
              'wire': 'customer_id',
              'loc': 'query',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': "The merchant's own id of the customer (the `customer.id` used when the token was created)."},
             {'py': 'page_size',
              'wire': 'page_size',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Items per page, 1 to 5 (PayPal limit; never more than 50). Default 5.'},
             {'py': 'page',
              'wire': 'page',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Page number to return, starting at 1 (1 to 10). Use it to read the next page.'},
             {'py': 'total_required',
              'wire': 'total_required',
              'loc': 'query',
              'req': False,
              'type': 'boolean',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Set true to also return the total number of items and pages.'}],
  'body': None,
  'oid': 'customer.payment-tokens.get'},
 {'name': 'paypal_payment_tokens_get',
  'method': 'GET',
  'path': '/v3/vault/payment-tokens/{id}',
  'cls': 'restricted_read',
  'summary': 'Returns a password / secret in plain text: the vault payment token id and the saved payment source. Shows one saved payment '
             'source (card brand and last digits, PayPal account reference); full card numbers and security codes are never '
             'returned.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the vault payment token.'}],
  'body': None,
  'oid': 'payment-tokens.get'},
 {'name': 'paypal_payment_tokens_delete',
  'method': 'DELETE',
  'path': '/v3/vault/payment-tokens/{id}',
  'cls': 'high_risk',
  'summary': "Delete a vault payment token. Removes the saved payment source from the customer's vault so it can no longer be "
             'charged.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the vault payment token to delete.'}],
  'body': None,
  'oid': 'payment-tokens.delete'},
 {'name': 'paypal_setup_tokens_create',
  'method': 'POST',
  'path': '/v3/vault/setup-tokens',
  'cls': 'high_risk',
  'summary': 'Returns a password / secret in plain text: the vault setup token id it creates. Creates a temporary setup token for a payment '
             'source; it is turned into a payment token after the customer approves it (the approval link is withheld by this '
             'server) and the token id is a credential.',
  'params': [{'py': 'pay_pal_request_id',
              'wire': 'PayPal-Request-Id',
              'loc': 'header',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Optional idempotency key (a unique string per request); PayPal remembers it for about 3 hours so a '
                      'repeated request is not run twice.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: `payment_source` (required; exactly one of card, paypal, venmo, ... with its details, e.g. '
                   'paypal needs `usage_type` and `experience_context`) and optional `customer`.',
           'ct': 'application/json'},
  'oid': 'setup-tokens.create'},
 {'name': 'paypal_setup_tokens_get',
  'method': 'GET',
  'path': '/v3/vault/setup-tokens/{id}',
  'cls': 'restricted_read',
  'summary': 'Returns a password / secret in plain text: the vault setup token id and its status. Shows a temporary setup token and the '
             'payment source attached to it, if any (card brand and last digits only).',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the vault setup token.'}],
  'body': None,
  'oid': 'setup-tokens.get'}]

# --- T-725 vendor hooks (managed by /work/tools/paypal_sync.py) ---
UNTESTED = True
EMPTY_WRITE_UNKNOWN = True  # a write answered 200 with no body is not confirmed; a real 204 is returned by the client as {"ok": true}
# Creates and captures must answer with the id of the record; an answer without it is reported as unknown.
ACK_KEY = "id"
ACK_ID = (
    "paypal_plans_create", "paypal_subscriptions_create", "paypal_payment_tokens_create", "paypal_setup_tokens_create",
    "paypal_orders_create", "paypal_orders_confirm", "paypal_orders_authorize", "paypal_orders_capture_full",
    "paypal_authorizations_capture", "paypal_authorizations_reauthorize", "paypal_captures_refund_full",
    "paypal_templates_create", "paypal_products_create", "paypal_webhooks_post", "paypal_web_profile_create",
)
NEVER_SERVED = ()  # secrets in plain text are served by restricted_read / high_risk tools, not withheld here

# Withheld from every tool, matched (case-insensitive, whole key name) at all nesting levels.
# PayPal money (amount, value, gross_amount, fee, currency_code), ids, status, dates and item names stay.
DROP_FIELDS = (
    "client_secret", "access_token", "refresh_token", "id_token", "secret", "password", "security_code", "cvv", "cvc",
    "expiry", "card_number", "number", "account_number", "routing_number", "iban", "bban", "tax_id", "ssn",
    "email", "email_address", "payer_email", "customer_email", "phone", "phone_number", "national_number",
    "address_line_1", "address_line_2", "address_line_3", "birth_date", "date_of_birth",
    "login", "username", "links", "href", "webhook_secret", "signing_secret", "transmission_sig",
    "token", "api_key", "signing_key", "verification_token", "url", "admin_area_1", "admin_area_2", "postal_code",
    "given_name", "surname", "full_name",
)
DROP_PATTERN = (
    r"^(?:[a-z0-9]+_)*(?:secret|password|passwd|access_token|refresh_token|id_token|security_code|cvv|cvc|"
    r"routing_number|account_number|iban|ssn|tax_id|card_number|birth_date|date_of_birth|username|"
    r"email|email_address|phone|phone_number|national_number|address_line_\d)$"
    r"|^(?:card_)?(?:number|expiry)$|^(?:login|links|href|[a-z_]+_url)$"
)
