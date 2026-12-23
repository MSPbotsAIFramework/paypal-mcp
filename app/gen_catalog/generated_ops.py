"""Generated from the vendor OpenAPI spec by t725 gen_tools.py; summaries and parameter text reviewed by hand."""
SPEC_VERSION = '1.0'
OPS = [{'name': 'paypal_products_create',
  'method': 'POST',
  'path': '/v1/catalogs/products',
  'cls': 'write',
  'summary': 'Create a catalog product (name and type are required). Products are the items that subscription plans are built '
             'on.',
  'params': [{'py': 'prefer',
              'wire': 'Prefer',
              'loc': 'header',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Response size: "return=minimal" (default) returns only id, name, type and create time; '
                      '"return=representation" returns the full product.'},
             {'py': 'pay_pal_request_id',
              'wire': 'PayPal-Request-Id',
              'loc': 'header',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Idempotency key (any unique string). PayPal remembers it for 72 hours and returns the first result '
                      'instead of creating a second product.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: name (required), type (required: PHYSICAL, DIGITAL or SERVICE), id (optional own ID), '
                   'description, category, image_url, home_url.',
           'ct': 'application/json'},
  'oid': 'products.create'},
 {'name': 'paypal_products_list',
  'method': 'GET',
  'path': '/v1/catalogs/products',
  'cls': 'read',
  'summary': 'List catalog products with their ID, name, description and create time; one page per call.',
  'params': [{'py': 'page_size',
              'wire': 'page_size',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Items per page, 1 to 20 (default 10; PayPal allows no more than 20 here).'},
             {'py': 'page',
              'wire': 'page',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Page number, starting at 1. For the next page repeat the call with page + 1 until the page comes back '
                      'short.'},
             {'py': 'total_required',
              'wire': 'total_required',
              'loc': 'query',
              'req': False,
              'type': 'boolean',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Set true to include total_items and total_pages in the answer (the default is false).'}],
  'body': None,
  'oid': 'products.list'},
 {'name': 'paypal_products_get',
  'method': 'GET',
  'path': '/v1/catalogs/products/{product_id}',
  'cls': 'read',
  'summary': 'Show the details of one catalog product by ID.',
  'params': [{'py': 'product_id',
              'wire': 'product_id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the product to show.'}],
  'body': None,
  'oid': 'products.get'},
 {'name': 'paypal_products_patch',
  'method': 'PATCH',
  'path': '/v1/catalogs/products/{product_id}',
  'cls': 'write',
  'summary': 'Update a catalog product by ID with a JSON Patch array. Only description, category, image_url and home_url can be '
             'changed (add, replace or remove).',
  'params': [{'py': 'product_id',
              'wire': 'product_id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the product to update.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON Patch array, e.g. [{"op": "replace", "path": "/description", "value": "New text"}]. Allowed paths: '
                   '/description, /category, /image_url, /home_url.',
           'ct': 'application/json'},
  'oid': 'products.patch'}]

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
