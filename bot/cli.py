"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
  # Market BUY
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL
  python -m bot.cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3500

  # Stop-Market BUY (bonus order type)
  python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from .client import BinanceClientError, BinanceFuturesClient, NetworkError
from .logging_config import setup_logger
from .orders import format_order_response, format_order_summary, place_order
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

load_dotenv()
logger = setup_logger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (in base asset units)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        help="Stop trigger price (required for STOP_MARKET orders)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Binance API key (overrides BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=None,
        help="Binance API secret (overrides BINANCE_API_SECRET env var)",
    )
    return parser


def run():
    parser = build_parser()
    args = parser.parse_args()

    # ── Resolve API credentials ──────────────────────────────────────────────
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(
            "\n[ERROR] API credentials not found.\n"
            "Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file,\n"
            "or pass them via --api-key and --api-secret.\n"
        )
        logger.error("Missing API credentials. Aborting.")
        sys.exit(1)

    # ── Validate inputs ──────────────────────────────────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValidationError as e:
        print(f"\n[VALIDATION ERROR] {e}\n")
        logger.warning("Validation failed: %s", e)
        sys.exit(1)

    # ── Print order summary ──────────────────────────────────────────────────
    print(format_order_summary(symbol, side, order_type, quantity, price, stop_price))

    # ── Place order ──────────────────────────────────────────────────────────
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    try:
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except BinanceClientError as e:
        print(f"\n[API ERROR] {e}\n")
        logger.error("Order placement failed (API error): %s", e)
        sys.exit(1)
    except NetworkError as e:
        print(f"\n[NETWORK ERROR] {e}\n")
        logger.error("Order placement failed (network): %s", e)
        sys.exit(1)
    except Exception as e:
        print(f"\n[UNEXPECTED ERROR] {e}\n")
        logger.exception("Unexpected error during order placement: %s", e)
        sys.exit(1)

    # ── Print response ───────────────────────────────────────────────────────
    print(format_order_response(response))
    print("  ✅  Order placed successfully!\n")
    logger.info("CLI completed successfully for order %s", response.get("orderId"))


if __name__ == "__main__":
    run()
