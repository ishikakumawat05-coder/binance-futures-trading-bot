"""
orders.py

Order placement orchestration: validates input, calls the client
layer, and formats a clean summary for CLI output. Kept separate
from cli.py so this logic is reusable/testable without argparse.
"""

from __future__ import annotations

import logging
from typing import Optional

from .client import BinanceFuturesTestnetClient
from .validators import validate_order_params

logger = logging.getLogger("trading_bot.orders")


def build_order_summary(params: dict) -> str:
    lines = [
        "Order Request Summary",
        "----------------------",
        f"Symbol:   {params['symbol']}",
        f"Side:     {params['side']}",
        f"Type:     {params['type']}",
        f"Quantity: {params['quantity']}",
    ]
    if params.get("price") is not None:
        lines.append(f"Price:    {params['price']}")
    return "\n".join(lines)


def build_response_summary(response: dict) -> str:
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", "N/A")

    lines = [
        "Order Response Details",
        "-----------------------",
        f"Order ID:      {order_id}",
        f"Status:        {status}",
        f"Executed Qty:  {executed_qty}",
        f"Avg Price:     {avg_price}",
    ]
    return "\n".join(lines)


def place_validated_order(
    client: BinanceFuturesTestnetClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Validate CLI input, place the order via the client layer, and
    return a result dict containing both the raw response and
    human-readable summaries for CLI printing.

    Raises ValueError on invalid input, or the underlying
    Binance exception types on API/network failure — the CLI layer
    is responsible for catching and reporting these.
    """
    params = validate_order_params(symbol, side, order_type, quantity, price)
    request_summary = build_order_summary(params)

    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["type"],
        quantity=params["quantity"],
        price=params["price"],
    )

    response_summary = build_response_summary(response)

    return {
        "request_summary": request_summary,
        "response_summary": response_summary,
        "raw_response": response,
    }
