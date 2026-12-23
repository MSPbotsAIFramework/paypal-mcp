"""Generated from the vendor OpenAPI spec by t725 gen_tools.py. Do not edit by hand."""
SPEC_VERSION = '1.0'
OPS = [{'name': 'paypal_search_get',
  'method': 'GET',
  'path': '/v1/reporting/transactions',
  'cls': 'restricted_read',
  'summary': 'List transactions. Lists transactions. Specify one or more query parameters to filter the transaction that appear in the '
             'response.<blockquote><strong>Notes:</strong> <ul><li>If you specify one or more optional query parameters, the '
             '<code>ending_balance</code> response field is empty.</li><li>It takes a maximum of three hours for executed transactions to '
             'appear in the list tra…',
  'params': [{'py': 'start_date',
              'wire': 'start_date',
              'loc': 'query',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a start date and time, in [Internet date and time '
                      'format](https://tools.ietf.org/html/rfc3339#section-5.6). Seconds are required. Fractional seconds are op…'},
             {'py': 'end_date',
              'wire': 'end_date',
              'loc': 'query',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by an end date and time, in [Internet date and time '
                      'format](https://tools.ietf.org/html/rfc3339#section-5.6). Seconds are required. Fractional seconds are opt…'},
             {'py': 'transaction_id',
              'wire': 'transaction_id',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a PayPal transaction ID. A valid transaction ID is 17 characters long, '
                      'except for an <a href="/docs/api/payments/v1/#definition-order">order ID</a>, which…'},
             {'py': 'transaction_type',
              'wire': 'transaction_type',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a PayPal transaction event code. See [Transaction event '
                      'codes](/docs/integration/direct/transaction-search/transaction-event-codes/).'},
             {'py': 'transaction_status',
              'wire': 'transaction_status',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a PayPal transaction status code. Value '
                      'is:<table><thead><tr><th>Status&nbsp;code</th><th>Description</th></tr></thead><tbody><tr><td><code>D</code></td><t…'},
             {'py': 'transaction_amount',
              'wire': 'transaction_amount',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a gross transaction amount range. Specify the range as `<start-range> '
                      'TO <end-range>`, where `<start-range>` is the lower limit of the gross PayPal transac…'},
             {'py': 'transaction_currency',
              'wire': 'transaction_currency',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a [three-character ISO-4217 currency '
                      'code](/api/rest/reference/currency-codes/) for the PayPal transaction currency.'},
             {'py': 'payment_instrument_type',
              'wire': 'payment_instrument_type',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a payment instrument type. Value is '
                      'either:<ul><li><code>CREDITCARD</code>. Returns a direct credit card transaction with a corresponding '
                      'value.</li><li><c…'},
             {'py': 'store_id',
              'wire': 'store_id',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a store ID.'},
             {'py': 'terminal_id',
              'wire': 'terminal_id',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a terminal ID.'},
             {'py': 'fields',
              'wire': 'fields',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Indicates which fields appear in the response. Value is a single field or a comma-separated list of fields. The '
                      '<code>transaction_info</code> value returns only the transaction details in the respons…'},
             {'py': 'balance_affecting_records_only',
              'wire': 'balance_affecting_records_only',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Indicates whether the response includes only balance-impacting transactions or all transactions. Value is '
                      'either:<ul><li><code>Y</code>. The default. The response includes only balance transactions.<…'},
             {'py': 'page_size',
              'wire': 'page_size',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'The number of items to return in the response. So, the combination of `page=1` and `page_size=20` returns the first '
                      '20 items. The combination of `page=2` and `page_size=20` returns the next 20 items.'},
             {'py': 'page',
              'wire': 'page',
              'loc': 'query',
              'req': False,
              'type': 'integer',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'The zero-relative start index of the entire list of items that are returned in the response. So, the combination of '
                      '`page=1` and `page_size=20` returns the first 20 items.'}],
  'body': None,
  'oid': 'search.get'},
 {'name': 'paypal_balances_get',
  'method': 'GET',
  'path': '/v1/reporting/balances',
  'cls': 'restricted_read',
  'summary': 'List all balances. List all balances. Specify date time to list balances for that time that appear in the '
             'response.<blockquote><strong>Notes:</strong> <ul><li>It takes a maximum of three hours for balances to appear in the list '
             'balances call.</li><li>This call lists balances upto the previous three years.</li></ul></blockquote>',
  'params': [{'py': 'as_of_time',
              'wire': 'as_of_time',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'List balances in the response at the date time provided, will return the last refreshed balance in the system when '
                      'not provided.'},
             {'py': 'currency_code',
              'wire': 'currency_code',
              'loc': 'query',
              'req': False,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'Filters the transactions in the response by a [three-character ISO-4217 currency '
                      'code](/api/rest/reference/currency-codes/) for the PayPal transaction currency.'}],
  'body': None,
  'oid': 'balances.get'}]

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
