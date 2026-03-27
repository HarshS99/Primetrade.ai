#!/usr/bin/env python3
"""
cli.py — CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  # Stop-Limit BUY
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 85000 --stop-price 84500

  # Interactive mode (guided prompts)
  python cli.py --interactive

Environment variables (or pass via args):
  BINANCE_API_KEY    — your testnet API key
  BINANCE_API_SECRET — your testnet API secret
"""

from __future__ import annotations

# Load .env file if present (must be before other imports that read env vars)
import bot.env_loader  # noqa: F401

import argparse
import os
import sys

from bot.client import BinanceFuturesClient, BinanceClientError
from bot.logging_config import setup_logging, get_logger
from bot.orders import dispatch_order
from bot.validators import validate_all, VALID_SIDES, VALID_ORDER_TYPES

# ── Bootstrap logging ──────────────────────────────────────────────────────────
setup_logging("DEBUG")
logger = get_logger("cli")


# ── Helpers ────────────────────────────────────────────────────────────────────

def _get_credentials(args: argparse.Namespace) -> tuple[str, str]:
    """
    Resolve API credentials from CLI args or environment variables.

    Priority: CLI args > environment variables.

    Returns:
        (api_key, api_secret) tuple.

    Raises:
        SystemExit: If credentials cannot be resolved.
    """
    api_key = args.api_key or os.environ.get("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.environ.get("BINANCE_API_SECRET", "")

    if not api_key:
        print("❌ API key missing. Set --api-key or BINANCE_API_KEY env var.")
        logger.error("API key not provided.")
        sys.exit(1)
    if not api_secret:
        print("❌ API secret missing. Set --api-secret or BINANCE_API_SECRET env var.")
        logger.error("API secret not provided.")
        sys.exit(1)

    return api_key, api_secret


def _interactive_mode() -> dict:
    """
    Guide the user through order entry with interactive prompts.

    Returns:
        Dict with all order parameters.
    """
    print("\n" + "═" * 50)
    print("  🤖  Binance Futures Testnet — Interactive Mode")
    print("═" * 50)

    # Symbol
    while True:
        symbol = input("\n  Symbol (e.g. BTCUSDT): ").strip()
        if symbol:
            break
        print("  ⚠  Symbol cannot be empty.")

    # Side
    while True:
        side = input(f"  Side ({'/'.join(sorted(VALID_SIDES))}): ").strip().upper()
        if side in VALID_SIDES:
            break
        print(f"  ⚠  Invalid side. Choose from: {', '.join(sorted(VALID_SIDES))}")

    # Order type
    while True:
        order_type = input(
            f"  Order type ({'/'.join(sorted(VALID_ORDER_TYPES))}): "
        ).strip().upper()
        if order_type in VALID_ORDER_TYPES:
            break
        print(f"  ⚠  Invalid type. Choose from: {', '.join(sorted(VALID_ORDER_TYPES))}")

    # Quantity
    while True:
        qty_str = input("  Quantity: ").strip()
        try:
            quantity = float(qty_str)
            if quantity > 0:
                break
            print("  ⚠  Quantity must be positive.")
        except ValueError:
            print("  ⚠  Enter a valid number.")

    # Price (LIMIT / STOP_LIMIT)
    price = None
    if order_type in {"LIMIT", "STOP_LIMIT"}:
        while True:
            price_str = input("  Limit price: ").strip()
            try:
                price = float(price_str)
                if price > 0:
                    break
                print("  ⚠  Price must be positive.")
            except ValueError:
                print("  ⚠  Enter a valid number.")

    # Stop price (STOP_LIMIT only)
    stop_price = None
    if order_type == "STOP_LIMIT":
        while True:
            sp_str = input("  Stop (trigger) price: ").strip()
            try:
                stop_price = float(sp_str)
                if stop_price > 0:
                    break
                print("  ⚠  Stop price must be positive.")
            except ValueError:
                print("  ⚠  Enter a valid number.")

    print()
    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }


# ── Argument parser ────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet — order placement CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Credentials
    cred = parser.add_argument_group("credentials")
    cred.add_argument(
        "--api-key",
        default="",
        metavar="KEY",
        help="Binance API key (or set BINANCE_API_KEY env var)",
    )
    cred.add_argument(
        "--api-secret",
        default="",
        metavar="SECRET",
        help="Binance API secret (or set BINANCE_API_SECRET env var)",
    )

    # Order params
    order = parser.add_argument_group("order parameters")
    order.add_argument("--symbol", metavar="SYMBOL", help="Trading pair (e.g. BTCUSDT)")
    order.add_argument(
        "--side",
        metavar="SIDE",
        help=f"Order side: {', '.join(sorted(VALID_SIDES))}",
    )
    order.add_argument(
        "--type",
        dest="order_type",
        metavar="TYPE",
        help=f"Order type: {', '.join(sorted(VALID_ORDER_TYPES))}",
    )
    order.add_argument("--quantity", metavar="QTY", help="Order quantity")
    order.add_argument("--price", metavar="PRICE", help="Limit price (LIMIT / STOP_LIMIT)")
    order.add_argument(
        "--stop-price",
        dest="stop_price",
        metavar="STOP_PRICE",
        help="Trigger price (STOP_LIMIT only)",
    )

    # Misc
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive prompt mode",
    )
    parser.add_argument(
        "--ping",
        action="store_true",
        help="Test connectivity to the testnet and exit",
    )
    parser.add_argument(
        "--log-level",
        default="DEBUG",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Set logging level (default: DEBUG)",
    )

    return parser


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Obtain credentials
    api_key, api_secret = _get_credentials(args)

    # Build client
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    # Ping-only mode
    if args.ping:
        ok = client.ping()
        sys.exit(0 if ok else 1)

    # Resolve order parameters
    if args.interactive:
        order_params = _interactive_mode()
    else:
        # All order params must be provided via CLI
        missing = []
        for field in ("symbol", "side", "order_type", "quantity"):
            if not getattr(args, field, None):
                missing.append(f"--{field.replace('_', '-')}")
        if missing:
            parser.error(
                f"The following arguments are required in non-interactive mode: "
                + ", ".join(missing)
                + "\n  Tip: Use --interactive for guided entry."
            )

        order_params = {
            "symbol": args.symbol,
            "side": args.side,
            "order_type": args.order_type,
            "quantity": args.quantity,
            "price": args.price,
            "stop_price": args.stop_price,
        }

    # Validate
    logger.info(
        "Validating order params: %s",
        {k: v for k, v in order_params.items() if v is not None},
    )
    try:
        validated = validate_all(**order_params)
    except ValueError as exc:
        print(f"\n❌ Validation Error: {exc}")
        logger.error("Validation failed: %s", exc)
        sys.exit(1)

    logger.info("Validation passed. Dispatching order...")

    # Place order
    try:
        dispatch_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
        )
    except BinanceClientError:
        sys.exit(1)
    except Exception as exc:
        logger.error("Fatal error: %s", exc, exc_info=True)
        print(f"❌ Fatal error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
