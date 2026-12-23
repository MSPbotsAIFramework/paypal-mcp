"""Generated from the vendor OpenAPI spec by t725 gen_tools.py; summaries and descriptions reviewed against the public spec."""
SPEC_VERSION = '1.0'
OPS = [{'name': 'paypal_trackers_batch_post',
  'method': 'POST',
  'path': '/v1/shipping/trackers-batch',
  'cls': 'write',
  'summary': 'Add tracking information for multiple PayPal transactions. Adds up to 50 trackers in one call; this PayPal '
             'endpoint is deprecated in favour of the Orders v2 API.',
  'params': [],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: `trackers` (required, list of `{transaction_id, tracking_number, status, carrier, ...}`).',
           'ct': 'application/json'},
  'oid': 'trackers-batch.post'},
 {'name': 'paypal_trackers_post',
  'method': 'POST',
  'path': '/v1/shipping/trackers',
  'cls': 'write',
  'summary': 'Add tracking information for PayPal transaction. Adds a tracking number and carrier to a PayPal transaction.',
  'params': [],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: `trackers` (required, list of `{transaction_id, tracking_number, status, carrier, ...}`).',
           'ct': 'application/json'},
  'oid': 'trackers.post'},
 {'name': 'paypal_trackers_batch_get',
  'method': 'GET',
  'path': '/v1/shipping/trackers',
  'cls': 'restricted_read',
  'summary': 'List tracking information. Lists the trackers of one PayPal transaction, optionally narrowed to a tracking number. '
             'The list is not paged.',
  'params': [{'py': 'transaction_id',
              'wire': 'transaction_id',
              'loc': 'query',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'PayPal transaction id to list trackers for.'},
             {'py': 'tracking_number',
              'wire': 'tracking_number',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Only the tracker with this tracking number.'},
             {'py': 'account_id',
              'wire': 'account_id',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Encrypted PayPal account id of the buyer or seller.'}],
  'body': None,
  'oid': 'trackers-batch.get'},
 {'name': 'paypal_trackers_put',
  'method': 'PUT',
  'path': '/v1/shipping/trackers/{id}',
  'cls': 'write',
  'summary': 'Update or cancel tracking information for PayPal transaction. Changes the tracker, or cancels it when status is '
             'CANCELLED.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Tracker id in the format `transaction_id-tracking_number`.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: `transaction_id` and `status` (SHIPPED, ON_HOLD, DELIVERED or CANCELLED) are required; optional '
                   '`tracking_number`, `carrier`, `notify_buyer`, ...',
           'ct': 'application/json'},
  'oid': 'trackers.put'},
 {'name': 'paypal_trackers_get',
  'method': 'GET',
  'path': '/v1/shipping/trackers/{id}',
  'cls': 'restricted_read',
  'summary': 'Show tracking information. Shows one tracker by id.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Tracker id in the format `transaction_id-tracking_number`.'},
             {'py': 'account_id',
              'wire': 'account_id',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Encrypted PayPal account id of the buyer or seller.'}],
  'body': None,
  'oid': 'trackers.get'}]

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
