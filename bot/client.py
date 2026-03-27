"""
Binance Futures Testnet client wrapper.
Handles authentication (HMAC-SHA256), request signing, and raw HTTP calls
using the `requests` library — no third-party Binance SDK required.
"""

from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any

import requests

from bot.logging_config import get_logger

logger = get_logger("client")

TESTNET_BASE_URL = "https://demo-fapi.binance.com"
RECV_WINDOW = 5000  # ms tolerance window for timestamp drift


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error {code}: {message}")


class BinanceFuturesClient:
    """
    Lightweight wrapper around the Binance USDT-M Futures REST API (Testnet).

    Args:
        api_key:    Your Binance Futures Testnet API key.
        api_secret: Your Binance Futures Testnet API secret.
        base_url:   Base URL for the API (defaults to testnet).
        timeout:    Request timeout in seconds.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = TESTNET_BASE_URL,
        timeout: int = 10,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
        self._api_key = api_key
        self._api_secret = api_secret
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self._api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.debug("BinanceFuturesClient initialised. base_url=%s", self._base_url)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _timestamp(self) -> int:
        """Return current UTC timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _sign(self, params: dict) -> str:
        """
        Create an HMAC-SHA256 signature for the given parameter dict.

        Args:
            params: Query/body parameters (must already include timestamp).

        Returns:
            Hex-encoded signature string.
        """
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        signed: bool = False,
    ) -> Any:
        """
        Make an HTTP request to the Binance Futures API.

        Args:
            method:   HTTP method string ('GET', 'POST', 'DELETE').
            endpoint: API endpoint path (e.g., '/fapi/v1/order').
            params:   Optional dict of query/body parameters.
            signed:   Whether to add timestamp + signature.

        Returns:
            Decoded JSON response.

        Raises:
            BinanceClientError: On API-level errors.
            requests.RequestException: On network-level failures.
        """
        url = f"{self._base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._timestamp()
            params["recvWindow"] = RECV_WINDOW
            params["signature"] = self._sign(params)

        logger.debug("→ %s %s | params=%s", method.upper(), endpoint, params)

        try:
            response = self._session.request(
                method=method,
                url=url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() != "GET" else None,
                timeout=self._timeout,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network connection error: %s", exc)
            raise
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out after %ss: %s", self._timeout, exc)
            raise
        except requests.exceptions.RequestException as exc:
            logger.error("Unexpected request error: %s", exc)
            raise

        logger.debug(
            "← HTTP %s | %s", response.status_code, response.text[:500]
        )

        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response (HTTP %s): %s", response.status_code, response.text)
            response.raise_for_status()
            return response.text

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            # Binance error responses always have a negative code
            if data["code"] < 0:
                raise BinanceClientError(data["code"], data.get("msg", "Unknown error"))

        response.raise_for_status()
        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def ping(self) -> bool:
        """
        Test connectivity to the Binance Futures API.

        Returns:
            True if reachable.
        """
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("Ping successful — testnet is reachable.")
            return True
        except Exception as exc:
            logger.error("Ping failed: %s", exc)
            return False

    def get_exchange_info(self, symbol: str | None = None) -> dict:
        """
        Fetch exchange information.

        Args:
            symbol: Optional symbol filter.

        Returns:
            Exchange info dict.
        """
        params = {"symbol": symbol} if symbol else {}
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

    def place_order(self, **params) -> dict:
        """
        Place a new Futures order.

        Args:
            **params: Binance order parameters (symbol, side, type, etc.).

        Returns:
            Order response dict from Binance.
        """
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def get_order(self, symbol: str, order_id: int) -> dict:
        """
        Query the status of an existing order.

        Args:
            symbol:   Trading symbol.
            order_id: Binance order ID.

        Returns:
            Order status dict.
        """
        return self._request(
            "GET",
            "/fapi/v1/order",
            params={"symbol": symbol, "orderId": order_id},
            signed=True,
        )

    def get_account(self) -> dict:
        """
        Fetch account information (balances, positions).

        Returns:
            Account info dict.
        """
        return self._request("GET", "/fapi/v2/account", signed=True)
