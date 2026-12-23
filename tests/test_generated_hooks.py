"""The template slim() with the PayPal vendor hooks: personal data and secrets go, money and ids stay."""
import importlib
import glob
import os

import pytest

PKGS = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(__file__), "..", "app", "gen_*")))

PAYLOAD = {
    "id": "5O190127TN364715T",
    "status": "COMPLETED",
    "create_time": "2026-12-23T10:00:00Z",
    "purchase_units": [{
        "reference_id": "default",
        "amount": {"currency_code": "USD", "value": "100.00"},
        "items": [{"name": "T-Shirt", "unit_amount": {"currency_code": "USD", "value": "50.00"}}],
        "payments": {"captures": [{
            "id": "3C679366HH908993F",
            "gross_amount": {"currency_code": "USD", "value": "100.00"},
            "seller_receivable_breakdown": {"paypal_fee": {"currency_code": "USD", "value": "3.50"}},
            "fee": {"value": "3.50"},
            "links": [{"href": "https://api.paypal.com/v2/x?token=abc", "rel": "self"}],
        }]},
        "shipping": {"address": {"address_line_1": "1 Main St", "address_line_2": "Apt 2", "admin_area_2": "SF",
                                 "country_code": "US"}},
    }],
    "payer": {
        "payer_id": "PAYERID1",
        "email_address": "a@b.com",
        "phone": {"phone_number": {"national_number": "5551234"}},
        "birth_date": "1990-01-01",
        "name": {"given_name": "Ann", "surname": "Lee"},
        "tax_info": {"tax_id": "123-45-6789", "tax_id_type": "BR_CPF"},
    },
    "payment_source": {"card": {"last_digits": "1234", "brand": "VISA", "number": "4111111111111111",
                                "security_code": "123", "expiry": "2030-01",
                                "bank": {"iban": "DE89", "routing_number": "021", "account_number": "9"}}},
    "client_secret": "s", "access_token": "t", "refresh_token": "r", "id_token": "i", "password": "p",
    "return_url": "https://x/y?token=1", "login": "u", "username": "u2", "webhook_secret": "w",
}

GONE = {"email_address", "phone", "phone_number", "national_number", "birth_date", "tax_id", "number", "security_code",
        "expiry", "iban", "routing_number", "account_number", "client_secret", "access_token", "refresh_token",
        "id_token", "password", "links", "href", "address_line_1", "address_line_2", "return_url", "login",
        "username", "webhook_secret", "token", "url", "admin_area_2", "postal_code", "given_name", "surname"}


def keys(o, acc=None):
    acc = set() if acc is None else acc
    if isinstance(o, dict):
        for k, v in o.items():
            acc.add(k)
            keys(v, acc)
    elif isinstance(o, list):
        for v in o:
            keys(v, acc)
    return acc


@pytest.mark.parametrize("pkg", PKGS)
def test_slim_drops_personal_and_secret_keys_keeps_money(pkg):
    g = importlib.import_module(f"app.{pkg}.generated")
    assert g.UNTESTED is True
    out = g.slim(PAYLOAD)
    assert not (keys(out) & GONE), keys(out) & GONE
    pu = out["purchase_units"][0]
    assert out["id"] == "5O190127TN364715T" and out["status"] == "COMPLETED"
    assert pu["amount"] == {"currency_code": "USD", "value": "100.00"}
    assert pu["items"][0]["name"] == "T-Shirt"
    cap = pu["payments"]["captures"][0]
    assert cap["gross_amount"]["value"] == "100.00"
    assert cap["fee"]["value"] == "3.50"
    assert cap["seller_receivable_breakdown"]["paypal_fee"]["value"] == "3.50"
    assert out["payer"]["payer_id"] == "PAYERID1"
    assert out["payment_source"]["card"]["last_digits"] == "1234"
    assert g.NEVER_SERVED == frozenset()
