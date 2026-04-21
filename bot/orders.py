from typing import Any, Dict, Optional

from .client import BinanceFuturesClient
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Place an order via the Binance Futures client and return the full response.

    Args:
        client:     Authenticated BinanceFuturesClient instance.
        symbol:     Trading pair, e.g. "BTCUSDT".
        side:       "BUY" or "SELL".
        order_type: "MARKET", "LIMIT", or "STOP_MARKET".
        quantity:   Order quantity in base asset units.
        price:      Limit price (required for LIMIT orders).
        stop_price: Stop trigger price (required for STOP_MARKET orders).

    Returns:
        Raw Binance API response dict.
    """
    logger.info(
        "Placing %s %s order | symbol=%s | qty=%s | price=%s | stop_price=%s",
        side,
        order_type,
        symbol,
        quantity,
        price,
        stop_price,
    )

    response = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    logger.info(
        "Order placed successfully | orderId=%s | status=%s | executedQty=%s | avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )

    return response


def format_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> str:
    """Return a human-readable summary of the order request."""
    lines = [
        "─" * 45,
        "  ORDER REQUEST SUMMARY",
        "─" * 45,
        f"  Symbol     : {symbol}",
        f"  Side       : {side}",
        f"  Type       : {order_type}",
        f"  Quantity   : {quantity}",
    ]
    if price is not None:
        lines.append(f"  Price      : {price}")
    if stop_price is not None:
        lines.append(f"  Stop Price : {stop_price}")
    lines.append("─" * 45)
    return "\n".join(lines)


def format_order_response(response: Dict[str, Any]) -> str:
    """Return a human-readable summary of the Binance order response."""
    lines = [
        "─" * 45,
        "  ORDER RESPONSE",
        "─" * 45,
        f"  Order ID   : {response.get('orderId', 'N/A')}",
        f"  Symbol     : {response.get('symbol', 'N/A')}",
        f"  Side       : {response.get('side', 'N/A')}",
        f"  Type       : {response.get('type', 'N/A')}",
        f"  Status     : {response.get('status', 'N/A')}",
        f"  Exec Qty   : {response.get('executedQty', 'N/A')}",
        f"  Avg Price  : {response.get('avgPrice', 'N/A')}",
        f"  Client OID : {response.get('clientOrderId', 'N/A')}",
        "─" * 45,
    ]
    return "\n".join(lines)
