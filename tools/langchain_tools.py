"""AgentPay developer primitive tools for Python 3.10+.

Set AGENTPAY_API_KEY in the server environment. Optionally set AGENTPAY_BASE_URL
to override https://api.agentpay.global for local testing.

Use a unique, saved action_id for each authorized intent. Reuse it and the
same inputs for identical retries within one day. Use a new set of tools for
each new action. Only expose the tools that the owner authorized.

    from langchain_core.tools import tool  # or from crewai.tools import tool
    tools = [tool(fn) for fn in agentpay_tools(action_id)]

Card reveal (POST /v1/cards/reveal) is intentionally not included in model tools.
Keep API keys and raw card numbers out of model inputs and logs.
"""

import json
import os
import re
from http.client import HTTPConnection, HTTPSConnection
from typing import Literal
from urllib.parse import urlencode, urlsplit

DEFAULT_BASE_URL = "https://api.agentpay.global"
UUID_RE = re.compile(r"^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
ACTION_ID_RE = re.compile(r"^[A-Za-z0-9_.-]{8,120}$")


def _request(path: str, body: dict | None = None, key: str | None = None) -> dict:
    token = os.environ.get("AGENTPAY_API_KEY", "")
    if not token or not token.isascii() or not token.isprintable() or " " in token:
        raise ValueError("Configure AGENTPAY_API_KEY on the server.")

    base_url = os.environ.get("AGENTPAY_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    parsed = urlsplit(base_url)
    local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if not parsed.hostname or (parsed.scheme != "https" and not local) or parsed.username:
        raise ValueError("Configure a valid AGENTPAY_BASE_URL.")

    headers = {"Authorization": f"Bearer {token}"}
    if body is not None:
        if not key:
            raise ValueError("Writes require an idempotency key.")
        headers.update({"Content-Type": "application/json", "Idempotency-Key": key})

    full_path = parsed.path.rstrip("/") + path
    conn_cls = HTTPSConnection if parsed.scheme == "https" else HTTPConnection
    conn = conn_cls(parsed.hostname, parsed.port, timeout=30)
    try:
        conn.request(
            "POST" if body is not None else "GET",
            full_path,
            body=json.dumps(body) if body is not None else None,
            headers=headers,
        )
        response = conn.getresponse()
        try:
            data = json.load(response)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise RuntimeError(f"Unexpected AgentPay response (HTTP {response.status}).") from None
        if isinstance(data, dict) and (response.status in (200, 202) or "error" in data):
            return data
        raise RuntimeError(f"Unexpected AgentPay response (HTTP {response.status}).")
    finally:
        conn.close()


def _check_id(value: str) -> str:
    if not isinstance(value, str) or not UUID_RE.fullmatch(value):
        raise ValueError("Use the exact UUID returned by AgentPay.")
    return value


def _cents(value: int) -> int:
    if type(value) is not int or not 1 <= value <= 100_000_000:
        raise ValueError("Use 1 to 100000000 whole USD cents.")
    return value


def _limit(value: int) -> int:
    if type(value) is not int or not 1 <= value <= 100:
        raise ValueError("Limit must be an integer between 1 and 100.")
    return value


def agentpay_tools(action_id: str):
    """Bind the host's stable request ID outside the model."""
    if not isinstance(action_id, str) or not ACTION_ID_RE.fullmatch(action_id):
        raise ValueError("Use a unique action ID such as a saved UUID.")

    def get_me() -> dict:
        """GET /v1/me. Verify account, agent status, approval, and environment."""
        return _request("/v1/me")

    def get_status() -> dict:
        """GET /v1/status. Check AgentPay service health module by module."""
        return _request("/v1/status")

    def get_wallet() -> dict:
        """GET /v1/wallet. Read frozen and available_cents before spending. Pending funds cannot be spent."""
        return _request("/v1/wallet")

    def quote_topup(
        amount_cents: int | None = None,
        method: Literal["card", "stablecoin"] | None = None,
    ) -> dict:
        """GET /v1/wallet/top-ups/quote. Quote fee_cents and total_cents for card or stablecoin."""
        query = {}
        if amount_cents is not None:
            query["amount_cents"] = _cents(amount_cents)
        if method is not None:
            if method not in ("card", "stablecoin"):
                raise ValueError("Choose card or stablecoin.")
            query["method"] = method
        suffix = f"?{urlencode(query)}" if query else ""
        return _request(f"/v1/wallet/top-ups/quote{suffix}")

    def create_topup_link(
        amount_cents: int,
        method: Literal["card", "stablecoin"] = "card",
        expect_total_cents: int | None = None,
    ) -> dict:
        """POST /v1/wallet/top-ups. Open a top-up in USD cents. Share top_up.total_cents and top_up.pay_url privately with the owner."""
        if method not in ("card", "stablecoin"):
            raise ValueError("Choose card or stablecoin.")
        body: dict = {"amount_cents": _cents(amount_cents), "method": method}
        if expect_total_cents is not None:
            if type(expect_total_cents) is not int or expect_total_cents < 1:
                raise ValueError("Use the quoted total in whole USD cents.")
            body["expect_total_cents"] = expect_total_cents
        return _request("/v1/wallet/top-ups", body, f"topup-{action_id}")

    def get_bank_transfer_instructions() -> dict:
        """GET /v1/wallet/bank-transfers/instructions. Get zero-fee bank transfer rails and account reference_code."""
        return _request("/v1/wallet/bank-transfers/instructions")

    def issue_card(
        limit_cents: int,
        name: str = "Card",
        type: Literal["single_use", "multi_use"] = "single_use",
        network: Literal["visa", "mastercard"] | None = None,
    ) -> dict:
        """POST /v1/cards. Reserve whole USD cents for a controlled virtual card. Returns card.card_id, never a card number or CVV."""
        if type not in ("single_use", "multi_use") or not isinstance(name, str) or len(name) > 60:
            raise ValueError("Choose single_use or multi_use and a name of up to 60 characters.")
        body: dict = {"limit_cents": _cents(limit_cents), "name": name, "type": type}
        if network is not None:
            if network not in ("visa", "mastercard"):
                raise ValueError("Choose visa or mastercard.")
            body["network"] = network
        return _request("/v1/cards", body, f"card-create-{action_id}")

    def list_cards(
        status: Literal["open", "closed", "all"] | None = None,
        limit: int | None = None,
    ) -> dict:
        """GET /v1/cards. List open, closed, or all controlled cards newest first."""
        query = {}
        if status is not None:
            if status not in ("open", "closed", "all"):
                raise ValueError("Choose open, closed, or all.")
            query["status"] = status
        if limit is not None:
            query["limit"] = _limit(limit)
        suffix = f"?{urlencode(query)}" if query else ""
        return _request(f"/v1/cards{suffix}")

    def get_card(card_id: str) -> dict:
        """GET /v1/cards/card. Read one card's status, limits, and balances by card_id. Never returns a PAN or CVV."""
        return _request(f"/v1/cards/card?card_id={_check_id(card_id)}")

    def set_card_limit(card_id: str, limit_cents: int) -> dict:
        """POST /v1/cards/limit. Change limit_cents on an active card."""
        cid = _check_id(card_id)
        return _request(
            "/v1/cards/limit",
            {"card_id": cid, "limit_cents": _cents(limit_cents)},
            f"card-limit-{action_id}",
        )

    def freeze_card(card_id: str) -> dict:
        """POST /v1/cards/freeze. Freeze a card so it cannot be charged until unfrozen."""
        return _request("/v1/cards/freeze", {"card_id": _check_id(card_id)}, f"card-freeze-{action_id}")

    def unfreeze_card(card_id: str) -> dict:
        """POST /v1/cards/unfreeze. Unfreeze a previously frozen card."""
        return _request("/v1/cards/unfreeze", {"card_id": _check_id(card_id)}, f"card-unfreeze-{action_id}")

    def close_card(card_id: str) -> dict:
        """POST /v1/cards/close. Permanently close a card and release unused funds back to the wallet."""
        return _request("/v1/cards/close", {"card_id": _check_id(card_id)}, f"card-close-{action_id}")

    def get_spend_status(card_id: str) -> dict:
        """GET /v1/cards/spend. Check purchase.status, purchase.settled, and cent amounts for a card_id."""
        return _request(f"/v1/cards/spend?card_id={_check_id(card_id)}")

    def list_store_connections() -> dict:
        """GET /v1/stores/connections. List saved store logins and connection health."""
        return _request("/v1/stores/connections")

    def connect_store(store_id: str) -> dict:
        """POST /v1/stores/connect. Start an owner store-login handoff for store_id (such as a store domain). Give handoff.url privately to the owner."""
        if not isinstance(store_id, str) or not 1 <= len(store_id.strip()) <= 200:
            raise ValueError("Provide a store_id of 1 to 200 characters.")
        return _request("/v1/stores/connect", {"store_id": store_id.strip()}, f"store-connect-{action_id}")

    def check_store_connection(connection_id: str) -> dict:
        """POST /v1/stores/check. Check whether a saved store login is still signed in."""
        return _request(
            "/v1/stores/check",
            {"connection_id": _check_id(connection_id)},
            f"store-check-{action_id}",
        )

    def disconnect_store(connection_id: str) -> dict:
        """POST /v1/stores/disconnect. Remove a saved store login and destroy stored session material."""
        return _request(
            "/v1/stores/disconnect",
            {"connection_id": _check_id(connection_id)},
            f"store-disconnect-{action_id}",
        )

    def list_events(
        after: int | None = None,
        limit: int | None = None,
        types: str | None = None,
    ) -> dict:
        """GET /v1/events. Read account events oldest first from cursor, optionally filtered by comma-separated event types."""
        query = {}
        if after is not None:
            if type(after) is not int or after < 0:
                raise ValueError("after must be a non-negative integer cursor.")
            query["after"] = after
        if limit is not None:
            query["limit"] = _limit(limit)
        if types is not None:
            if not isinstance(types, str) or len(types) > 400:
                raise ValueError("types must be a comma-separated string of up to 400 characters.")
            query["types"] = types
        suffix = f"?{urlencode(query)}" if query else ""
        return _request(f"/v1/events{suffix}")

    return [
        get_me, get_status, get_wallet, quote_topup, create_topup_link,
        get_bank_transfer_instructions, issue_card, list_cards, get_card,
        set_card_limit, freeze_card, unfreeze_card, close_card, get_spend_status,
        list_store_connections, connect_store, check_store_connection,
        disconnect_store, list_events,
    ]
