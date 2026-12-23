"""Generated from the vendor OpenAPI spec by t725 gen_tools.py; summaries and parameter text reviewed by hand."""
SPEC_VERSION = '1.0'
OPS = [{'name': 'paypal_web_profile_create',
  'method': 'POST',
  'path': '/v1/payment-experience/web-profiles',
  'cls': 'write',
  'summary': 'Create a web experience profile (the look and flow of the PayPal checkout pages: brand name, logo, locale, '
             'shipping and address prompts). The profile name must be unique.',
  'params': [{'py': 'pay_pal_request_id',
              'wire': 'PayPal-Request-Id',
              'loc': 'header',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Idempotency key (any unique string). PayPal remembers it for three hours and returns the first result '
                      'instead of creating a second profile.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: name (required, unique), temporary (true: removed by PayPal after 3 hours), flow_config '
                   '(landing_page_type, bank_txn_pending_url, user_action), input_fields (no_shipping, address_override, '
                   'allow_note), presentation (brand_name, logo_image, locale_code, return_url_text).',
           'ct': 'application/json'},
  'oid': 'web-profile.create'},
 {'name': 'paypal_web_profile_get_list',
  'method': 'GET',
  'path': '/v1/payment-experience/web-profiles',
  'cls': 'read',
  'summary': 'List the web experience profiles of the account (PayPal returns at most the latest 20; there is no paging).',
  'params': [],
  'body': None,
  'oid': 'web-profile.get-list'},
 {'name': 'paypal_web_profile_update',
  'method': 'PUT',
  'path': '/v1/payment-experience/web-profiles/{id}',
  'cls': 'write',
  'summary': 'Replace a web experience profile by ID. Any profile setting left out of the body is removed.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the profile to replace.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'Complete new profile as JSON. name (required, unique), temporary (true: removed by PayPal after 3 hours), '
                   'flow_config (landing_page_type, bank_txn_pending_url, user_action), input_fields (no_shipping, '
                   'address_override, allow_note), presentation (brand_name, logo_image, locale_code, return_url_text).',
           'ct': 'application/json'},
  'oid': 'web-profile.update'},
 {'name': 'paypal_web_profile_partial_update',
  'method': 'PATCH',
  'path': '/v1/payment-experience/web-profiles/{id}',
  'cls': 'write',
  'summary': 'Change single settings of a web experience profile by ID with a JSON Patch array; other settings stay as they are.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the profile to change.'}],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON Patch array, e.g. [{"op": "replace", "path": "/presentation/brand_name", "value": "Acme"}] (op: add, '
                   'remove, replace, move, copy, test; path is relative to the profile).',
           'ct': 'application/json'},
  'oid': 'web-profile.partial-update'},
 {'name': 'paypal_web_profile_get',
  'method': 'GET',
  'path': '/v1/payment-experience/web-profiles/{id}',
  'cls': 'read',
  'summary': 'Show the details of one web experience profile by ID.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the profile to show.'}],
  'body': None,
  'oid': 'web-profile.get'},
 {'name': 'paypal_web_profile_delete',
  'method': 'DELETE',
  'path': '/v1/payment-experience/web-profiles/{id}',
  'cls': 'high_risk',
  'summary': 'Delete a web experience profile by ID.',
  'params': [{'py': 'id',
              'wire': 'id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'ID of the profile to delete.'}],
  'body': None,
  'oid': 'web-profile.delete'}]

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
