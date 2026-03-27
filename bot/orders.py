"""
Order placement logic for Binance Futures Testnet.
Wraps the BinanceFuturesClient and maps validated params to API payloads.
"""

from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import get_logger

logger = get_logger("orders")


def _build_order_summary(params: dict) -> str:
    """Return a human-readable string for the order request."""
    lines = [
        "┌─────────── Order Request ───────────",
        f"│  Symbol    : {params.get('symbol')}",
        f"│  Side      : {params.get('side')}",
        f"│  Type      : {params.get('type')}",
        f"│  Quantity  : {params.get('quantity')}",
    ]
    if params.get("price"):
        lines.append(f"│  Price     : {params.get('price')}")
    if params.get("stopPrice"):
        lines.append(f"│  Stop Price: {params.get('stopPrice')}")
    lines.append("└─────────────────────────────────────")
    return "\n".join(lines)


def _build_response_summary(response: dict) -> str:
    """Return a human-readable string for the order response."""
    lines = [
        "┌─────────── Order Response ──────────",
        f"│  Order ID    : {response.get('orderId', 'N/A')}",
        f"│  Client ID   : {response.get('clientOrderId', 'N/A')}",
        f"│  Symbol      : {response.get('symbol', 'N/A')}",
        f"│  Side        : {response.get('side', 'N/A')}",
        f"│  Type        : {response.get('type', 'N/A')}",
        f"│  Status      : {response.get('status', 'N/A')}",
        f"│  Executed Qty: {response.get('executedQty', 'N/A')}",
        f"│  Avg Price   : {response.get('avgPrice', 'N/A')}",
        f"│  Price       : {response.get('price', 'N/A')}",
        f"│  Time In Force: {response.get('timeInForce', 'N/A')}",
    ]
    lines.append("└─────────────────────────────────────")
    return "\n".join(lines)


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """
    Place a MARKET order on Binance Futures.

    Args:
        client:   Authenticated BinanceFuturesClient instance.
        symbol:   Trading symbol (e.g., 'BTCUSDT').
        side:     'BUY' or 'SELL'.
        quantity: Order quantity.

    Returns:
        Binance API order response dict.

    Raises:
        BinanceClientError: On API errors.
        requests.RequestException: On network errors.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    summary = _build_order_summary(params)
    logger.info("Placing MARKET order...\n%s", summary)
    print(summary)

    try:
        response = client.place_order(**params)
        resp_summary = _build_response_summary(response)
        logger.info("MARKET order placed successfully.\n%s", resp_summary)
        print(resp_summary)
        print("✅ Order placed successfully!")
        return response
    except BinanceClientError as exc:
        logger.error("API error placing MARKET order: %s", exc)
        print(f"❌ API Error {exc.code}: {exc.message}")
        raise
    except Exception as exc:
        logger.error("Unexpected error placing MARKET order: %s", exc)
        print(f"❌ Error: {exc}")
        raise


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """
    Place a LIMIT order on Binance Futures.

    Args:
        client:        Authenticated BinanceFuturesClient instance.
        symbol:        Trading symbol (e.g., 'BTCUSDT').
        side:          'BUY' or 'SELL'.
        quantity:      Order quantity.
        price:         Limit price.
        time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        Binance API order response dict.

    Raises:
        BinanceClientError: On API errors.
        requests.RequestException: On network errors.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    summary = _build_order_summary(params)
    logger.info("Placing LIMIT order...\n%s", summary)
    print(summary)

    try:
        response = client.place_order(**params)
        resp_summary = _build_response_summary(response)
        logger.info("LIMIT order placed successfully.\n%s", resp_summary)
        print(resp_summary)
        print("✅ Order placed successfully!")
        return response
    except BinanceClientError as exc:
        logger.error("API error placing LIMIT order: %s", exc)
        print(f"❌ API Error {exc.code}: {exc.message}")
        raise
    except Exception as exc:
        logger.error("Unexpected error placing LIMIT order: %s", exc)
        print(f"❌ Error: {exc}")
        raise


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """
    Place a STOP_MARKET / STOP order on Binance Futures.

    Binance uses type=STOP for a stop-limit order on futures.

    Args:
        client:        Authenticated BinanceFuturesClient instance.
        symbol:        Trading symbol.
        side:          'BUY' or 'SELL'.
        quantity:      Order quantity.
        price:         Limit price (triggered after stop).
        stop_price:    Trigger price.
        time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        Binance API order response dict.

    Raises:
        BinanceClientError: On API errors.
        requests.RequestException: On network errors.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP",
        "quantity": quantity,
        "price": price,
        "stopPrice": stop_price,
        "timeInForce": time_in_force,
    }

    summary = _build_order_summary(params)
    logger.info("Placing STOP_LIMIT order...\n%s", summary)
    print(summary)

    try:
        response = client.place_order(**params)
        resp_summary = _build_response_summary(response)
        logger.info("STOP_LIMIT order placed successfully.\n%s", resp_summary)
        print(resp_summary)
        print("✅ Order placed successfully!")
        return response
    except BinanceClientError as exc:
        logger.error("API error placing STOP_LIMIT order: %s", exc)
        print(f"❌ API Error {exc.code}: {exc.message}")
        raise
    except Exception as exc:
        logger.error("Unexpected error placing STOP_LIMIT order: %s", exc)
        print(f"❌ Error: {exc}")
        raise


def dispatch_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
    stop_price: float | None = None,
) -> dict[str, Any]:
    """
    Route an order to the correct placement function.

    Args:
        client:     Authenticated client.
        symbol:     Symbol string.
        side:       'BUY' or 'SELL'.
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.
        quantity:   Order quantity.
        price:      Limit price (required for LIMIT / STOP_LIMIT).
        stop_price: Trigger price (required for STOP_LIMIT).

    Returns:
        Binance API order response dict.
    """
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price)  # type: ignore[arg-type]
    elif order_type == "STOP_LIMIT":
        return place_stop_limit_order(client, symbol, side, quantity, price, stop_price)  # type: ignore[arg-type]
    else:
        raise ValueError(f"Unsupported order type: {order_type}")
