"""Review checks for the orders, payments, invoicing and payouts generated tools."""
import importlib
import json
import re

import httpx
import pytest

try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:
    from fastmcp import FastMCP
    _V1 = False

from app import context as _ctx
from app.paypal_client import GeneratedClient

_ctx.paypal_client_id.set("id")
_ctx.paypal_client_secret.set("sec")
_ctx.paypal_environment.set("sandbox")

PKGS = ["orders", "payments", "invoicing", "payouts"]
MODS = {p: importlib.import_module(f"app.gen_{p}.generated") for p in PKGS}
OPSS = {p: importlib.import_module(f"app.gen_{p}.generated_ops").OPS for p in PKGS}
ALL = [(p, o) for p in PKGS for o in OPSS[p]]
IDS = [o["name"] for _, o in ALL]
HTML = re.compile(r"<[a-zA-Z/][^>]*>|&\w+;|…")


def _app(pkg):
    app = FastMCP("t")
    MODS[pkg].register(app, lambda: GeneratedClient(), check_grant=lambda n: True)
    return app


async def _tools(app):
    return app._tool_manager.list_tools() if _V1 else await app.list_tools()


@pytest.mark.parametrize("pkg,op", ALL, ids=IDS)
def test_no_html_or_truncation(pkg, op):
    texts = [op["summary"], op["body"]["desc"] if op["body"] else ""] + [p["desc"] for p in op["params"]]
    for t in texts:
        assert not HTML.search(t or ""), (op["name"], t)
    assert not op["summary"].endswith("...")
    assert len(op["summary"]) < 400


@pytest.mark.parametrize("pkg,op", ALL, ids=IDS)
def test_effects_for_every_change(pkg, op):
    effects = importlib.import_module(f"app.gen_{pkg}.generated_notes").EFFECTS
    if op["cls"] in ("write", "high_risk"):
        assert len(effects.get(op["name"], "")) > 40, op["name"]


@pytest.mark.parametrize("pkg", PKGS)
@pytest.mark.asyncio
async def test_registered_tools(pkg):
    tools = await _tools(_app(pkg))
    by = {t.name: t for t in tools}
    assert set(by) == {o["name"] for o in OPSS[pkg]}
    for o in OPSS[pkg]:
        t = by[o["name"]]
        assert "confirm" not in t.parameters.get("properties", {})
        assert not HTML.search(t.description)
        assert (t.meta or {}).get("requiresExplicitGrant") is True
        if o["cls"] in ("write", "high_risk"):
            assert t.annotations.readOnlyHint is False
            assert importlib.import_module(f"app.gen_{pkg}.generated_notes").EFFECTS[o["name"]] in t.description
        else:
            assert t.annotations.readOnlyHint is True


@pytest.mark.parametrize("pkg,op", ALL, ids=IDS)
def test_list_paging_capped(pkg, op):
    names = {p["py"] for p in op["params"]}
    if {"page", "page_size"} <= names:
        d = next(p["desc"] for p in op["params"] if p["py"] == "page_size")
        assert "50" in d


def test_templates_are_restricted():
    cls = {o["name"]: o["cls"] for o in OPSS["invoicing"]}
    assert cls["paypal_templates_list"] == cls["paypal_templates_get"] == "restricted_read"


def test_no_secret_returning_tools():
    for p in PKGS:
        assert not MODS[p].NEVER_SERVED


def test_withheld_fields_removed():
    G = MODS["invoicing"]
    data = {"id": "INV2-1", "status": "SENT", "amount": {"value": "10.00", "currency_code": "USD"},
            "primary_recipients": [{"billing_info": {"email_address": "a@b.c", "phone": {"national_number": "123"},
                                                     "name": {"full_name": "A B"}}}],
            "links": [{"href": "https://x", "rel": "self"}],
            "payment_source": {"card": {"number": "4111", "security_code": "123", "expiry": "2030-01"}}}
    out = json.loads(G.render(data, frozenset({"page", "page_size"})))
    text = json.dumps(out)
    for leak in ("a@b.c", "123", "4111", "2030-01", "https://x"):
        assert leak not in text
    assert out["amount"]["value"] == "10.00" and out["status"] == "SENT"


def test_paging_hint_on_truncation():
    G = MODS["invoicing"]
    out = json.loads(G.render({"items": [{"id": str(i)} for i in range(80)]}, frozenset({"page", "page_size"})))
    note = out["items"][-1]["_truncated"]
    assert "page_size=50" in note and "page" in note
    out = json.loads(MODS["orders"].render({"items": [{"id": str(i)} for i in range(80)]}, frozenset()))
    assert "no paging parameter" in out["items"][-1]["_truncated"]


@pytest.mark.asyncio
async def test_call_trims_and_hints(monkeypatch):
    async def send(client, request, **kw):
        await request.aread()
        if request.url.path.endswith("/oauth2/token"):
            return httpx.Response(200, json={"access_token": "t", "token_type": "Bearer"}, request=request)
        body = {"items": [{"id": str(i), "email_address": "x@y.z"} for i in range(70)]}
        return httpx.Response(200, json=body, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    app = _app("invoicing")
    res = await app.call_tool("paypal_invoices_list", {"page_size": 50})
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    text = "\n".join(getattr(c, "text", str(c)) for c in content)
    assert "x@y.z" not in text and "page_size=50" in text
