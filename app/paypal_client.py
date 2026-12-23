"""Async PayPal REST API client.

Request-scoped: a new PaypalClient is constructed per tool call from the
credentials in the current request context (app/context.py) and is never
reused or cached across requests (SOP S3.4; "Decisions made by DEV01" in
docs/tickets/PRD-21314.md -- token minted fresh per request, never cached).
"""

from __future__ import annotations

import asyncio
import base64
import time
import uuid
from typing import Any

import httpx

from app.errors import NOT_RUN_429, UNKNOWN_OUTCOME, PaypalMcpError, map_paypal_status, unknown_outcome
from app.logging_utils import log_event
from app.settings import settings

_SANDBOX_HOST = "api-m.sandbox.paypal.com"
_LIVE_HOST = "api-m.paypal.com"

# Statuses worth retrying; everything else fails fast (SOP S5).
_RETRYABLE_STATUSES = {429, 500, 502, 503, 504}


class PaypalClient:
    """One PayPal REST API session for a single MCP tool call."""

    def __init__(self, client_id: str, client_secret: str, environment: str) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        # One id per tool call, used to correlate this client's log lines
        # (design doc S7 Observability: "trace id ... per request").
        self.trace_id = uuid.uuid4().hex[:12]
        base_url = _LIVE_HOST if environment == "live" else _SANDBOX_HOST
        self._base_url = f"https://{base_url}"
        self._http = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(
                connect=settings.connect_timeout_seconds,
                read=settings.read_timeout_seconds,
                write=settings.read_timeout_seconds,
                pool=settings.read_timeout_seconds,
            ),
            follow_redirects=False,
        )

    def _log(self, **fields: object) -> None:
        log_event(trace_id=self.trace_id, **fields)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> "PaypalClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()

    async def _mint_token(self) -> str:
        """POST /v1/oauth2/token. Minted fresh for this call, never cached (SOP S3.4)."""
        basic = base64.b64encode(f"{self._client_id}:{self._client_secret}".encode()).decode()
        try:
            resp = await self._http.post(
                "/v1/oauth2/token",
                headers={
                    "Authorization": f"Basic {basic}",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                content="grant_type=client_credentials",
            )
        except httpx.HTTPError as exc:
            raise PaypalMcpError("upstream_error", f"PayPal token request failed: {exc}") from None

        if resp.status_code != 200:
            # Per the fixed error table, any token-mint failure is treated as
            # unauthorized -- a client credentials grant has no other failure
            # mode that matters to the caller (AC7). Never log the credential
            # headers or request body here (SOP S6, AC7).
            self._log(event="paypal_token_mint", status=resp.status_code, outcome="unauthorized")
            raise PaypalMcpError("unauthorized", "PayPal rejected the supplied credentials")

        body = resp.json()
        token = body.get("access_token")
        if not token:
            raise PaypalMcpError("unauthorized", "PayPal token response had no access_token")
        return token

    async def request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        idempotency_key: str | None = None,
        expect_body: bool = False,
    ) -> dict[str, Any]:
        """Issue one PayPal REST call with a fresh token.

        GET is retried on 429/5xx/network errors (SOP S5, AC12). Any other method is sent exactly once:
        no retry, no redirect following; an unclear outcome is reported as unknown. ``expect_body`` marks a
        write whose success must carry a JSON body (a create).
        """
        token = await self._mint_token()
        headers = {"Authorization": f"Bearer {token}"}
        if idempotency_key:
            headers["PayPal-Request-Id"] = idempotency_key
        if method.upper() != "GET":
            return await self._write_once(method, path, headers, json_body, params, expect_body)

        deadline = time.monotonic() + 120  # SOP S5: total call time, including retries, < 120s
        started = time.monotonic()
        attempt = 0
        last_error: PaypalMcpError | None = None

        while attempt <= settings.max_retries:
            if time.monotonic() >= deadline:
                break
            try:
                resp = await self._http.request(
                    method, path, headers=headers, json=json_body, params=params
                )
            except httpx.HTTPError as exc:
                last_error = PaypalMcpError("upstream_error", f"PayPal request failed: {exc}")
                self._log(event="paypal_api_call", method=method, path=path, outcome="network_error", attempt=attempt)
                attempt += 1
                await asyncio.sleep(min(2**attempt, 5))
                continue

            if resp.status_code < 300:
                self._log(
                    event="paypal_api_call", method=method, path=path, status=resp.status_code,
                    latency_ms=round((time.monotonic() - started) * 1000), attempt=attempt,
                )
                return {} if not resp.content else resp.json()

            debug_id = _debug_id(resp)
            if resp.status_code not in _RETRYABLE_STATUSES:
                self._log(
                    event="paypal_api_call", method=method, path=path, status=resp.status_code,
                    debug_id=debug_id, latency_ms=round((time.monotonic() - started) * 1000), attempt=attempt,
                )
                raise map_paypal_status(resp.status_code, _error_message(resp))

            last_error = map_paypal_status(resp.status_code, _error_message(resp))
            self._log(
                event="paypal_api_call", method=method, path=path, status=resp.status_code,
                debug_id=debug_id, outcome="retrying", attempt=attempt,
            )
            attempt += 1
            if attempt > settings.max_retries:
                break
            await asyncio.sleep(_retry_delay(resp, attempt))

        self._log(
            event="paypal_api_call", method=method, path=path, outcome="retry_budget_exhausted",
            latency_ms=round((time.monotonic() - started) * 1000), attempt=attempt,
        )
        raise last_error or PaypalMcpError("upstream_error", "PayPal request failed with no response")


    async def _write_once(self, method, path, headers, json_body, params, expect_body):
        started = time.monotonic()
        try:
            resp = await self._http.request(method, path, headers=headers, json=json_body, params=params)
        except httpx.HTTPError as exc:
            self._log(event="paypal_api_call", method=method, path=path, outcome="unknown", error=type(exc).__name__)
            raise unknown_outcome(detail=type(exc).__name__) from None
        status = resp.status_code
        self._log(
            event="paypal_api_call", method=method, path=path, status=status, debug_id=_debug_id(resp),
            latency_ms=round((time.monotonic() - started) * 1000), attempt=0,
        )
        if status == 429:
            raise PaypalMcpError("rate_limited", NOT_RUN_429, retryable=True, http_status=429)
        if 400 <= status < 500 and status != 408:
            err = map_paypal_status(status, _error_message(resp))
            err.retryable = False
            err.http_status = status
            raise err
        if status >= 300 or status == 408:
            raise unknown_outcome(status)
        if not resp.content:
            if expect_body:
                raise unknown_outcome(status, "empty response")
            return {}
        try:
            data = resp.json()
        except ValueError:
            raise unknown_outcome(status, "response was not JSON") from None
        if not isinstance(data, dict):
            raise unknown_outcome(status, "unexpected response")
        return data


def _debug_id(resp: httpx.Response) -> str | None:
    try:
        body = resp.json()
    except ValueError:
        return None
    return body.get("debug_id") if isinstance(body, dict) else None


def _error_message(resp: httpx.Response) -> str:
    try:
        body = resp.json()
    except ValueError:
        return f"PayPal returned HTTP {resp.status_code}"
    if not isinstance(body, dict):
        return f"PayPal returned HTTP {resp.status_code}"
    name = body.get("name") or body.get("error")
    message = body.get("message") or body.get("error_description")
    debug_id = body.get("debug_id")
    parts = [str(p) for p in (name, message) if p]
    text = ": ".join(parts) if parts else f"PayPal returned HTTP {resp.status_code}"
    issues = _details(body.get("details"))[:200]
    suffix = (f" details: {issues}" if issues else "") + (f" (debug_id={debug_id})" if debug_id else "")
    if len(text) + len(suffix) > 400:
        text = text[: max(400 - len(suffix) - 1, 20)] + "…"
    return (text + suffix)[:400]


def _details(details: Any) -> str:
    if not isinstance(details, list):
        return ""
    out = []
    for d in details[:5]:
        if not isinstance(d, dict):
            continue
        bits = [str(d[k]) for k in ("issue", "field", "description") if d.get(k)]
        if bits:
            out.append("/".join(bits[:2]) + (f" - {bits[2]}" if len(bits) > 2 else ""))
    return "; ".join(out)


def _retry_delay(resp: httpx.Response, attempt: int) -> float:
    retry_after = resp.headers.get("Retry-After")
    if retry_after:
        try:
            return float(retry_after)
        except ValueError:
            pass
    return min(2**attempt, 5)


class PaypalHTTPError(Exception):
    """Non-2xx (or token/credential failure) as seen by the spec-generated tools; the tools map ``status_code`` to the error envelope."""

    def __init__(self, status_code: int, message: str, *, refused: bool | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.refused = refused  # True: PayPal refused the change (real reason in the message); False: outcome unknown


_CODE_STATUS = {"unauthorized": 401, "not_configured": 401, "invalid_argument": 400, "not_found": 404, "rate_limited": 429}


class GeneratedClient:
    """Adapter for the spec-generated tools (gen_*/generated.py).

    Credentials come from the request context only; a fresh PaypalClient (and a freshly minted token, never cached)
    is used per call. Returns only the response body. Reads are retried on 429/5xx; writes are sent exactly once (no retry, no
    redirect following); only 429 is reported as not carried out. Extra spec headers
    (Prefer, PayPal-Request-Id, ...) are passed through unchanged.
    """

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: Any = None,
        headers: dict[str, str] | None = None,
        side_effect: bool = False,
        **_unused: Any,
    ) -> Any:
        from app.context import current_credentials

        if _unused or not path.startswith("/"):
            raise PaypalHTTPError(400, "Unsupported request shape")
        try:
            client_id, client_secret, environment = current_credentials()
        except RuntimeError as exc:
            raise PaypalHTTPError(401, str(exc)) from None
        is_read = method.upper() == "GET" and not side_effect
        async with PaypalClient(client_id, client_secret, environment) as pc:
            try:
                token = await pc._mint_token()
            except PaypalMcpError as exc:
                raise PaypalHTTPError(_CODE_STATUS.get(exc.code, 502), exc.message, refused=True)  # nothing was sent from None
            hdrs = {**(headers or {}), "Authorization": f"Bearer {token}"}
            deadline = time.monotonic() + 120
            attempt = 0
            while True:
                try:
                    resp = await pc._http.request(method, path, headers=hdrs, json=json_body, params=params or None)
                except httpx.TimeoutException as exc:
                    if is_read and attempt < settings.max_retries and time.monotonic() < deadline:
                        attempt += 1
                        await asyncio.sleep(min(2**attempt, 5))
                        continue
                    raise PaypalHTTPError(504, f"Timed out calling PayPal: {type(exc).__name__}", refused=False) from None
                except httpx.HTTPError as exc:
                    if is_read and attempt < settings.max_retries and time.monotonic() < deadline:
                        attempt += 1
                        await asyncio.sleep(min(2**attempt, 5))
                        continue
                    if is_read:
                        raise PaypalHTTPError(502, f"Network error calling PayPal: {type(exc).__name__}") from None
                    raise PaypalHTTPError(502, f"Network error calling PayPal: {type(exc).__name__}", refused=False) from None
                if resp.status_code < 300:
                    if resp.status_code == 204:
                        return None if is_read else {"ok": True}  # a real 204 confirms a write
                    if not resp.content:
                        return None  # empty 200: no confirmation for a write
                    try:
                        return resp.json()
                    except ValueError:
                        if not is_read:
                            raise PaypalHTTPError(resp.status_code, "PayPal answered with a body that is not JSON", refused=False) from None
                        return {"text": resp.text[:2000]}
                if is_read and resp.status_code in _RETRYABLE_STATUSES and attempt < settings.max_retries and time.monotonic() < deadline:
                    attempt += 1
                    await asyncio.sleep(_retry_delay(resp, attempt))
                    continue
                st = resp.status_code
                if st >= 300 and st < 400:
                    raise PaypalHTTPError(st, f"PayPal answered with a redirect (HTTP {st}); not followed", refused=False)
                refused = None if is_read else (400 <= st < 500 and st not in (408, 429))
                raise PaypalHTTPError(st, _error_message(resp), refused=refused)
