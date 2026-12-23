"""Wiring tests for the spec-generated tools on the real server object: default-off, grant gating,
bearer token minted per call, extra spec headers, write retry rules."""

from __future__ import annotations

import importlib
import json

import httpx
import pytest
import respx
from fastmcp import Client

from app.context import paypal_client_id, paypal_client_secret, paypal_environment
from app.server import _GENERATED_MODULES, build_mcp

BASE = "https://api-m.sandbox.paypal.com"


@pytest.fixture(autouse=True)
def _creds(monkeypatch):
    toks = [paypal_client_id.set("id"), paypal_client_secret.set("sec"), paypal_environment.set("sandbox")]
    async def _no_sleep(*_a, **_k):
        return None
    monkeypatch.setattr("app.paypal_client.asyncio.sleep", _no_sleep)
    yield
    for v, t in zip((paypal_client_id, paypal_client_secret, paypal_environment), toks):
        v.reset(t)


@pytest.fixture(autouse=True)
def _gate_open(monkeypatch):
    """The in-process client has no HTTP request, so the explicit-tools header cannot be sent: open the gate here.
    The real gate (header present / absent) is covered over HTTP in test_explicit.py."""
    for m in ("app", *_GENERATED_MODULES):
        mod = importlib.import_module("app.explicit" if m == "app" else f"app.{m}.explicit")
        monkeypatch.setattr(mod, "opened", lambda _name=None: True)


def _all_classes(check_grant):
    """A server with every generated class registered: only plain reads are served in production (SERVED),
    the write / high_risk / restricted_read code stays covered here."""
    from fastmcp import FastMCP

    from app.paypal_client import GeneratedClient

    mcp = FastMCP(name="t")
    for mod in _GENERATED_MODULES:
        importlib.import_module(f"app.{mod}.generated").register(
            mcp, GeneratedClient, check_grant=check_grant, served=("read", "restricted_read", "write", "high_risk")
        )
    return mcp


def _router():
    r = respx.mock(assert_all_called=False)
    r.post(f"{BASE}/v1/oauth2/token").mock(return_value=httpx.Response(200, json={"access_token": "tok-1", "token_type": "Bearer"}))
    return r


async def _call(mcp, name, args):
    async with Client(mcp) as c:
        res = await c.call_tool(name, args, raise_on_error=False)
    return json.loads(res.content[0].text)


async def _names(mcp):
    async with Client(mcp) as c:
        return {t.name: t for t in await c.list_tools()}


async def test_default_registers_no_generated_tool_and_grant_registers_all():
    base = set(await _names(build_mcp()))
    granted = await _names(build_mcp(check_grant=lambda n: True))
    gen = [t for n, t in granted.items() if n not in base]
    # every class is registered (generated.SERVED), each one gated behind the explicit-grant header
    expected = sum(
        1 for m in _GENERATED_MODULES for op in importlib.import_module(f"app.{m}.generated_ops").OPS
        if op["cls"] in ("read", "restricted_read", "write", "high_risk")
    )
    assert len(gen) == expected > 0
    assert all((t.meta or {}).get("requiresExplicitGrant") is True for t in gen)


async def test_denied_grant_does_not_call_vendor():
    with _router() as r:
        out = await _call(build_mcp(check_grant=lambda n: n != "paypal_plans_get"), "paypal_plans_get", {"id": "P-1"})
        assert r.calls.call_count == 0
    assert out["error"]["code"] == "unauthorized"


async def test_read_mints_token_and_sends_bearer_and_query():
    with _router() as r:
        route = r.get(f"{BASE}/v1/billing/plans").mock(return_value=httpx.Response(200, json={"plans": [{"id": "P-1", "x": None}]}))
        out = await _call(build_mcp(check_grant=lambda n: True), "paypal_plans_list", {"product_id": "PROD-1", "page_size": 5})
        req = route.calls.last.request
    assert req.headers["authorization"] == "Bearer tok-1"
    assert req.url.params["product_id"] == "PROD-1" and req.url.params["page_size"] == "5"
    assert out == {"plans": [{"id": "P-1"}]}


async def test_write_has_no_confirm_sends_request_id_and_is_not_replayed_after_5xx():
    args = {"body": {"plan_id": "P-1"}, "pay_pal_request_id": "rid-1"}
    with _router() as r:
        route = r.post(f"{BASE}/v1/billing/subscriptions").mock(return_value=httpx.Response(503, json={"message": "x"}))
        mcp = _all_classes(lambda n: True)
        tool = (await _names(mcp))["paypal_subscriptions_create"]
        assert "confirm" not in tool.inputSchema.get("properties", {})
        out = await _call(mcp, "paypal_subscriptions_create", args)
        assert route.call_count == 1
        req = route.calls.last.request
    assert out["error"]["code"] == "upstream_error" and out["error"]["retryable"] is False
    assert req.headers["paypal-request-id"] == "rid-1" and json.loads(req.content) == {"plan_id": "P-1"}


async def test_write_never_retried_read_retried_on_5xx():
    with _router() as r:
        w = r.post(f"{BASE}/v1/billing/subscriptions/I-1/cancel").mock(
            side_effect=[httpx.Response(429, headers={"Retry-After": "0"}, json={}), httpx.Response(204)])
        g = r.get(f"{BASE}/v1/billing/plans/P-1").mock(side_effect=[httpx.Response(502, json={}), httpx.Response(200, json={"id": "P-1"})])
        mcp = _all_classes(lambda n: True)
        out = await _call(mcp, "paypal_subscriptions_cancel", {"id": "I-1", "body": {"reason": "r"}})
        await _call(mcp, "paypal_plans_get", {"id": "P-1"})
        assert w.call_count == 1 and g.call_count == 2  # a change is sent once; 429 means it was not carried out
        assert out["error"]["http_status"] == 429 and out["error"]["retryable"] is True
