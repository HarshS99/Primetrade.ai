"""
Input validators for trading bot CLI parameters.
All validators raise ValueError with descriptive messages on failure.
"""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

# Minimum quantity guard — Binance enforces per-symbol minimums;
# this is a basic sanity check only.
MIN_QUANTITY = 0.0
MIN_PRICE = 0.0


def validate_symbol(symbol: str) -> str:
    """
    Validate trading pair symbol.

    Args:
        symbol: Trading symbol string (e.g., BTCUSDT).

    Returns:
        Uppercased symbol string.

    Raises:
        ValueError: If the symbol is invalid.
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValueError(
            f"Symbol '{symbol}' contains invalid characters. "
            "Use alphanumeric characters only (e.g., BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL'.

    Returns:
        Uppercased side string.

    Raises:
        ValueError: If side is not BUY or SELL.
    """
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT'.

    Returns:
        Uppercased order type string.

    Raises:
        ValueError: If order type is not supported.
    """
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str | float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Quantity as string or float.

    Returns:
        Positive float quantity.

    Raises:
        ValueError: If quantity is not a positive number.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity '{quantity}' is not a valid number.")

    if qty <= MIN_QUANTITY:
        raise ValueError(f"Quantity must be greater than {MIN_QUANTITY}. Got: {qty}.")

    return qty


def validate_price(price: str | float | None, order_type: str) -> float | None:
    """
    Validate price based on order type.

    Args:
        price: Price as string or float (required for LIMIT / STOP_LIMIT).
        order_type: The validated order type string.

    Returns:
        Positive float price, or None for MARKET orders.

    Raises:
        ValueError: If price is required but missing, or is not a positive number.
    """
    if order_type == "MARKET":
        return None  # Price not required for market orders

    if price is None:
        raise ValueError(
            f"Price is required for {order_type} orders. "
            "Provide it with --price."
        )

    try:
        p = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price '{price}' is not a valid number.")

    if p <= MIN_PRICE:
        raise ValueError(f"Price must be greater than {MIN_PRICE}. Got: {p}.")

    return p


def validate_stop_price(stop_price: str | float | None, order_type: str) -> float | None:
    """
    Validate stop price for STOP_LIMIT orders.

    Args:
        stop_price: Stop-trigger price.
        order_type: The validated order type string.

    Returns:
        Positive float stop price, or None for non-STOP_LIMIT orders.

    Raises:
        ValueError: If stop price is required but missing or invalid.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValueError(
            "Stop price (--stop-price) is required for STOP_LIMIT orders."
        )

    try:
        sp = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price '{stop_price}' is not a valid number.")

    if sp <= MIN_PRICE:
        raise ValueError(f"Stop price must be greater than {MIN_PRICE}. Got: {sp}.")

    return sp


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
    stop_price: str | float | None = None,
) -> dict:
    """
    Run all validations and return a clean params dict.

    Returns:
        dict with keys: symbol, side, order_type, quantity, price, stop_price.

    Raises:
        ValueError: On the first validation failure encountered.
    """
    v_symbol = validate_symbol(symbol)
    v_side = validate_side(side)
    v_type = validate_order_type(order_type)
    v_qty = validate_quantity(quantity)
    v_price = validate_price(price, v_type)
    v_stop = validate_stop_price(stop_price, v_type)

    return {
        "symbol": v_symbol,
        "side": v_side,
        "order_type": v_type,
        "quantity": v_qty,
        "price": v_price,
        "stop_price": v_stop,
    }
