"""Writes are sent exactly once and report their outcome honestly; reads keep their retries."""

from __future__ import annotations

import asyncio
import json
import logging

import httpx
import pytest

from app import context as ctx
from app.paypal_client import GeneratedClient, PaypalHTTPError
from tests.conftest import SANDBOX_BASE

ORDERS = f"{SANDBOX_BASE}/v2/checkout/orders"
UNKNOWN = "Result unknown: the change may already have been carried out. Check in PayPal first"
NOT_RUN = "Not carried out: PayPal is rate limiting (HTTP 429). Nothing was changed. Wait a moment, then it can be sent again."


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    async def _fast(*a, **k):
        return None

    monkeypatch.setattr(asyncio, "sleep", _fast)


def _err(text):
    return json.loads(text)["error"]


# --- hand-written tools -------------------------------------------------------------------------------------------

BAD = {
    "500": lambda: httpx.Response(500, json={"name": "INTERNAL_SERVER_ERROR"}),
    "502": lambda: httpx.Response(502, text="bad gateway"),
    "timeout": httpx.ReadTimeout("slow"),
    "disconnect": httpx.RemoteProtocolError("closed"),
    "connect": httpx.ConnectError("down"),
    "302": lambda: httpx.Response(302, headers={"Location": "https://api-m.sandbox.paypal.com/elsewhere"}),
    "empty": lambda: httpx.Response(201),
    "nonjson": lambda: httpx.Response(201, text="<html>ok</html>"),
}


def _mock(route, key):
    v = BAD[key]
    if isinstance(v, Exception):
        route.mock(side_effect=v)
    else:
        route.mock(side_effect=lambda request: v())


@pytest.mark.parametrize("key", list(BAD))
async def test_create_order_unknown_outcome_sent_once(paypal, call_tool, key):
    route = paypal.post(ORDERS)
    _mock(route, key)
    other = paypal.get("https://api-m.sandbox.paypal.com/elsewhere")
    err = _err(await call_tool("paypal_create_order", {"currency": "USD", "amount": "1.00"}))
    assert route.call_count == 1
    assert other.call_count == 0
    assert err["message"].startswith(UNKNOWN)
    assert err["retryable"] is False
    assert err["code"] == "upstream_error"


@pytest.mark.parametrize("key", ["500", "timeout", "302"])
async def test_other_writes_sent_once(paypal, call_tool, key):
    cap = paypal.post(f"{ORDERS}/O1/capture")
    ref = paypal.post(f"{SANDBOX_BASE}/v2/payments/captures/C1/refund")
    snd = paypal.post(f"{SANDBOX_BASE}/v2/invoicing/invoices/I1/send")
    inv = paypal.post(f"{SANDBOX_BASE}/v2/invoicing/invoices")
    for r in (cap, ref, snd, inv):
        _mock(r, key)
    for name, args in [
        ("paypal_capture_order", {"order_id": "O1"}),
        ("paypal_refund_capture", {"capture_id": "C1"}),
        ("paypal_send_invoice", {"invoice_id": "I1"}),
        ("paypal_create_invoice", {"recipient_email": "a@b.c", "items": []}),
    ]:
        err = _err(await call_tool(name, args))
        assert err["message"].startswith(UNKNOWN), name
        assert err["retryable"] is False
    assert [r.call_count for r in (cap, ref, snd, inv)] == [1, 1, 1, 1]


async def test_http_status_reported_when_known(paypal, call_tool):
    paypal.post(ORDERS).mock(return_value=httpx.Response(503, json={}))
    assert _err(await call_tool("paypal_create_order", {"currency": "USD", "amount": "1"}))["http_status"] == 503


async def test_write_429_not_carried_out_and_retryable(paypal, call_tool):
    route = paypal.post(ORDERS).mock(return_value=httpx.Response(429, headers={"Retry-After": "1"}, json={"name": "RATE_LIMIT_REACHED"}))
    err = _err(await call_tool("paypal_create_order", {"currency": "USD", "amount": "1"}))
    assert route.call_count == 1
    assert err["message"] == NOT_RUN
    assert err["retryable"] is True
    assert err["code"] == "rate_limited"


async def test_write_4xx_shows_real_reason_with_details(paypal, call_tool):
    body = {
        "name": "UNPROCESSABLE_ENTITY", "message": "Business validation error", "debug_id": "dbg123",
        "details": [{"issue": "CAPTURE_FULLY_REFUNDED", "description": "Already refunded", "field": "/amount"}],
    }
    route = paypal.post(f"{SANDBOX_BASE}/v2/payments/captures/C1/refund").mock(return_value=httpx.Response(422, json=body))
    err = _err(await call_tool("paypal_refund_capture", {"capture_id": "C1"}))
    assert route.call_count == 1
    assert err["code"] == "invalid_argument"
    assert err["retryable"] is False
    for s in ("UNPROCESSABLE_ENTITY", "Business validation error", "dbg123", "CAPTURE_FULLY_REFUNDED", "Already refunded"):
        assert s in err["message"]
    assert err["http_status"] == 422


async def test_get_still_retries_on_429_and_5xx(paypal, call_tool):
    route = paypal.get(f"{ORDERS}/O1").mock(side_effect=[
        httpx.Response(429), httpx.Response(503), httpx.ReadTimeout("x"),
        httpx.Response(200, json={"id": "O1", "status": "CREATED", "purchase_units": []}),
    ])
    out = json.loads(await call_tool("paypal_get_order", {"order_id": "O1"}))
    assert out["id"] == "O1"
    assert route.call_count == 4


async def test_get_gives_up_after_retries(paypal, call_tool):
    route = paypal.get(f"{ORDERS}/O1").mock(return_value=httpx.Response(500, json={}))
    err = _err(await call_tool("paypal_get_order", {"order_id": "O1"}))
    assert route.call_count > 1
    assert err["retryable"] is True


async def test_send_invoice_step_two_failure_says_sent(paypal, call_tool):
    s = paypal.post(f"{SANDBOX_BASE}/v2/invoicing/invoices/I9/send").mock(return_value=httpx.Response(202, json={}))
    paypal.get(f"{SANDBOX_BASE}/v2/invoicing/invoices/I9").mock(return_value=httpx.Response(404, json={"name": "RESOURCE_NOT_FOUND"}))
    err = _err(await call_tool("paypal_send_invoice", {"invoice_id": "I9"}))
    assert s.call_count == 1
    assert "WAS sent" in err["message"] and "I9" in err["message"]
    assert err["retryable"] is False


async def test_send_invoice_with_empty_send_body_is_ok(paypal, call_tool):
    paypal.post(f"{SANDBOX_BASE}/v2/invoicing/invoices/I1/send").mock(return_value=httpx.Response(202))
    paypal.get(f"{SANDBOX_BASE}/v2/invoicing/invoices/I1").mock(return_value=httpx.Response(200, json={"id": "I1", "status": "SENT"}))
    assert json.loads(await call_tool("paypal_send_invoice", {"invoice_id": "I1"})) == {"id": "I1", "status": "SENT"}


async def test_no_secret_or_token_in_logs_or_errors(paypal, call_tool, caplog):
    caplog.set_level(logging.DEBUG)
    paypal.post(ORDERS).mock(return_value=httpx.Response(500, json={}))
    out = await call_tool("paypal_create_order", {"currency": "USD", "amount": "1"})
    paypal.get(f"{ORDERS}/O1").mock(return_value=httpx.Response(401, json={"name": "AUTH"}))
    out += await call_tool("paypal_get_order", {"order_id": "O1"})
    blob = out + caplog.text
    for secret in ("placeholder-client-secret", "fake-access-token", "Bearer ", "Basic "):
        assert secret not in blob


# --- GeneratedClient ----------------------------------------------------------------------------------------------


@pytest.fixture
def creds():
    toks = (ctx.paypal_client_id.set("id"), ctx.paypal_client_secret.set("sec"), ctx.paypal_environment.set("sandbox"))
    yield
    ctx.paypal_client_id.reset(toks[0])
    ctx.paypal_client_secret.reset(toks[1])
    ctx.paypal_environment.reset(toks[2])


@pytest.mark.parametrize("key", ["500", "502", "timeout", "disconnect", "302"])
async def test_generated_write_single_shot_unknown(paypal, creds, key):
    route = paypal.post(ORDERS)
    _mock(route, key)
    other = paypal.get("https://api-m.sandbox.paypal.com/elsewhere")
    with pytest.raises(PaypalHTTPError) as ei:
        await GeneratedClient().request("POST", "/v2/checkout/orders", json_body={})
    assert route.call_count == 1 and other.call_count == 0
    assert ei.value.refused is False
    if key == "302":
        assert ei.value.status_code == 302
    if key == "timeout":
        assert ei.value.status_code == 504


async def test_generated_write_non_json_2xx_is_error_not_success(paypal, creds):
    route = paypal.post(ORDERS).mock(return_value=httpx.Response(200, text="<html/>"))
    with pytest.raises(PaypalHTTPError) as ei:
        await GeneratedClient().request("POST", "/v2/checkout/orders", json_body={})
    assert route.call_count == 1 and ei.value.refused is False


async def test_generated_write_429_single_shot(paypal, creds):
    route = paypal.post(ORDERS).mock(return_value=httpx.Response(429))
    with pytest.raises(PaypalHTTPError) as ei:
        await GeneratedClient().request("POST", "/v2/checkout/orders", json_body={})
    assert route.call_count == 1 and ei.value.status_code == 429


async def test_generated_write_4xx_keeps_real_reason(paypal, creds):
    body = {"name": "INVALID_REQUEST", "message": "Request is not well-formed", "debug_id": "d1",
            "details": [{"field": "/purchase_units/0/amount", "issue": "MISSING_REQUIRED_PARAMETER", "description": "Amount is required"}]}
    paypal.post(ORDERS).mock(return_value=httpx.Response(400, json=body))
    with pytest.raises(PaypalHTTPError) as ei:
        await GeneratedClient().request("POST", "/v2/checkout/orders", json_body={})
    msg = str(ei.value)
    assert ei.value.refused is True and len(msg) <= 400
    for s in ("INVALID_REQUEST", "Request is not well-formed", "MISSING_REQUIRED_PARAMETER", "Amount is required", "/purchase_units/0/amount", "d1"):
        assert s in msg


async def test_generated_error_message_capped(paypal, creds):
    body = {"name": "N", "message": "m" * 900, "debug_id": "dbg", "details": [{"issue": "I" * 500}] * 9}
    paypal.post(ORDERS).mock(return_value=httpx.Response(400, json=body))
    with pytest.raises(PaypalHTTPError) as ei:
        await GeneratedClient().request("POST", "/v2/checkout/orders", json_body={})
    assert len(str(ei.value)) <= 400 and "dbg" in str(ei.value)


async def test_generated_get_still_retries(paypal, creds):
    route = paypal.get(f"{ORDERS}/O1").mock(side_effect=[httpx.Response(429), httpx.Response(500), httpx.ReadTimeout("t"), httpx.Response(200, json={"id": "O1"})])
    assert await GeneratedClient().request("GET", "/v2/checkout/orders/O1") == {"id": "O1"}
    assert route.call_count == 4


async def test_generated_envelope_end_to_end(paypal, creds, monkeypatch):
    import importlib

    for m in ("app.explicit", "app.gen_orders.explicit"):
        monkeypatch.setattr(importlib.import_module(m), "opened", lambda _n=None: True)
    from fastmcp import Client, FastMCP

    from app.gen_orders import generated as G
    from app.paypal_client import GeneratedClient as GC

    app = FastMCP("t")
    G.register(app, GC, check_grant=lambda n: True, served=("read", "restricted_read", "write", "high_risk"))

    async def run(resp):
        route = paypal.post(f"{ORDERS}/O1/authorize").mock(**resp)
        async with Client(app) as c:
            res = await c.call_tool("paypal_orders_authorize", {"id": "O1", "body": {"k": "v"}}, raise_on_error=False)
        text = "\n".join(getattr(c, "text", str(c)) for c in res.content)
        assert text.startswith("{"), text
        n = route.call_count
        route.reset()
        return n, json.loads(text)["error"]

    n, e = await run({"side_effect": httpx.ReadTimeout("t")})
    assert n == 1 and e["message"].startswith("Result unknown") and e["retryable"] is False
    n, e = await run({"return_value": httpx.Response(500, json={})})
    assert n == 1 and e["message"].startswith("Result unknown") and e["retryable"] is False and e["http_status"] == 500
    n, e = await run({"return_value": httpx.Response(429, json={})})
    assert n == 1 and e["message"].startswith("Not carried out") and e["retryable"] is True
    n, e = await run({"return_value": httpx.Response(422, json={"name": "UNPROCESSABLE_ENTITY", "message": "bad"})})
    assert "UNPROCESSABLE_ENTITY" in e["message"] and e["retryable"] is False


@pytest.mark.parametrize("resp", [httpx.Response(200), httpx.Response(204), httpx.Response(201, json={})])
async def test_generated_create_without_id_is_unknown(paypal, creds, monkeypatch, resp):
    import importlib

    for m in ("app.explicit", "app.gen_orders.explicit"):
        monkeypatch.setattr(importlib.import_module(m), "opened", lambda _n=None: True)
    from fastmcp import Client, FastMCP

    from app.gen_orders import generated as G
    from app.paypal_client import GeneratedClient as GC

    app = FastMCP("t")
    G.register(app, GC, check_grant=lambda n: True)
    paypal.post(ORDERS).mock(return_value=resp)
    async with Client(app) as c:
        res = await c.call_tool("paypal_orders_create", {"body": {"intent": "CAPTURE"}}, raise_on_error=False)
    err = json.loads(res.content[0].text)["error"]
    assert "may already have been carried out" in err["message"] and err["retryable"] is False


@pytest.mark.parametrize("body", [[1], "bad gateway", 5])
@pytest.mark.parametrize("status", [200, 502, 422])
async def test_hand_write_with_non_object_json_is_not_an_unexpected_failure(paypal, call_tool, status, body):
    paypal.post(ORDERS).mock(return_value=httpx.Response(status, json=body))
    err = _err(await call_tool("paypal_create_order", {"currency": "USD", "amount": "1"}))
    assert "Unexpected failure" not in err["message"]
    if status != 422:
        assert err["retryable"] is False


async def test_invoice_search_refuses_email_and_phone_filters():
    from app.gen_invoicing.generated_ops import OPS
    from app.server import _invoice_search_guard

    op = next(o for o in OPS if o["name"] == "paypal_invoices_search_invoices")
    for body in ({"recipient_email": "a@b.c"}, {"recipient_phone": "1"}, {"recipient_first_name": "Ann"}):
        assert "not supported" in await _invoice_search_guard(op, {"body": body}, None)
    assert await _invoice_search_guard(op, {"body": {"status": ["SENT"]}}, None) is None


def test_secret_tools_say_so_first():
    from app.gen_vault.generated_ops import OPS

    for op in OPS:
        if op["name"] in ("paypal_payment_tokens_create", "paypal_setup_tokens_create"):
            assert op["summary"].startswith("Returns a password / secret in plain text")


@pytest.mark.parametrize(("resp", "ok"), [(httpx.Response(204), True), (httpx.Response(200), False)])
async def test_generated_204_write_is_ok_but_empty_200_is_unknown(paypal, creds, monkeypatch, resp, ok):
    import importlib

    for m in ("app.explicit", "app.gen_payments.explicit"):
        monkeypatch.setattr(importlib.import_module(m), "opened", lambda _n=None: True)
    from fastmcp import Client, FastMCP

    from app.gen_payments import generated as G
    from app.paypal_client import GeneratedClient as GC

    app = FastMCP("t")
    G.register(app, GC, check_grant=lambda n: True)
    route = paypal.post("/v2/payments/authorizations/A1/void").mock(return_value=resp)
    async with Client(app) as c:
        res = await c.call_tool("paypal_authorizations_void", {"authorization_id": "A1"}, raise_on_error=False)
    assert route.call_count == 1
    body = json.loads(res.content[0].text)
    if ok:
        assert body == {"ok": True}
    else:
        assert "may already have been carried out" in body["error"]["message"] and body["error"]["retryable"] is False
