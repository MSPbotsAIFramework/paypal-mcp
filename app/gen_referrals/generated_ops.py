"""Generated from the vendor OpenAPI spec by t725 gen_tools.py. Do not edit by hand."""
SPEC_VERSION = '2.0'
OPS = [{'name': 'paypal_partner_referrals_create',
  'method': 'POST',
  'path': '/v2/customer/partner-referrals',
  'cls': 'high_risk',
  'summary': 'Create partner referral. Creates a partner referral that is shared by the partner or API caller. The partner referral is '
             "used to onboard the seller, and contains the seller's personal, business, financial and operations.",
  'params': [],
  'body': {'kind': 'json',
           'req': True,
           'desc': 'JSON object with fields: business_entity, capabilities, email, financial_instruments, individual_owners, '
                   'legal_consents*, legal_country_code, operations*, outside_process_dependencies, partner_config_override, '
                   'payout_attributes, preferred_language_code, products, tracking_id (* = required)',
           'ct': 'application/json'},
  'oid': 'partner-referrals.create'},
 {'name': 'paypal_partner_referrals_read',
  'method': 'GET',
  'path': '/v2/customer/partner-referrals/{partner_referral_id}',
  'cls': 'restricted_read',
  'summary': 'Show referral data. Shows details by ID for referral data that was shared by the partner or API caller.',
  'params': [{'py': 'partner_referral_id',
              'wire': 'partner_referral_id',
              'loc': 'path',
              'req': True,
              'type': 'string',
              'item': None,
              'enum': None,
              'csv': False,
              'desc': 'The ID of the partner-referrals data for which to show details.'}],
  'body': None,
  'oid': 'partner-referrals.read'}]
