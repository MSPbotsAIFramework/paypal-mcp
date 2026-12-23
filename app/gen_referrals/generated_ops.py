"""Generated from the vendor OpenAPI spec by t725 gen_tools.py; summaries and parameter text reviewed by hand."""
SPEC_VERSION = '2.0'
OPS = [{'name': 'paypal_partner_referrals_create',
  'method': 'POST',
  'path': '/v2/customer/partner-referrals',
  'cls': 'high_risk',
  'summary': "Create a partner referral to onboard a seller: submits the seller's business, owner, product and legal-consent "
             'details to PayPal and creates a sign-up link for the seller. The links in the response (including the onboarding '
             'URL) are withheld by this server.',
  'params': [],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object: operations (required, e.g. [{"operation": "API_INTEGRATION", "api_integration_preference": '
                   '{...}}]), legal_consents (required, e.g. [{"type": "SHARE_DATA_CONSENT", "granted": true}]), products, '
                   'capabilities, tracking_id, partner_config_override, individual_owners, business_entity, '
                   'financial_instruments, email, legal_country_code, preferred_language_code.',
           'ct': 'application/json'},
  'oid': 'partner-referrals.create'},
 {'name': 'paypal_partner_referrals_read',
  'method': 'GET',
  'path': '/v2/customer/partner-referrals/{partner_referral_id}',
  'cls': 'restricted_read',
  'summary': 'Show the referral data a partner submitted for a seller, by partner referral ID. Returns sensitive seller '
             'onboarding data (business and owner details, addresses, capabilities); email, phone, tax and bank identifiers and '
             'links are withheld.',
  'params': [{'py': 'partner_referral_id',
              'wire': 'partner_referral_id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'The partner referral ID returned when the referral was created.'}],
  'body': None,
  'oid': 'partner-referrals.read'}]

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
