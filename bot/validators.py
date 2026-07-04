"""
validators.py

Input validation for CLI-supplied order parameters. Raising
ValueError here keeps validation errors distinguishable from
API/network errors in the CLI's exception handling.
"""

from __future__ import annotations

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Minimal symbol sanity check — Binance symbols are uppercase alnum,
# e.g. BTCUSDT, ETHUSDT. A full exchangeInfo lookup could be added
# for stricter validation, but this keeps the tool dependency-light.
def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.isalnum():
        raise ValueError(f"Invalid symbol '{symbol}'. Expected e.g. 'BTCUSDT'.")
    return symbol.upper()


def validate_side(side: str) -> str:
    side_upper = side.upper()
    if side_upper not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {VALID_SIDES}.")
    return side_upper


def validate_order_type(order_type: str) -> str:
    type_upper = order_type.upper()
    if type_upper not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {VALID_ORDER_TYPES}."
        )
    return type_upper


def validate_quantity(quantity: float) -> float:
    if quantity is None or quantity <= 0:
        raise ValueError(f"Quantity must be a positive number, got '{quantity}'.")
    return float(quantity)


def validate_price(price, order_type: str):
    """
    LIMIT orders require a positive price. MARKET orders must NOT
    receive a price (Binance API will reject it).
    """
    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise ValueError("A positive 'price' is required for LIMIT orders.")
        return float(price)

    if order_type == "MARKET" and price is not None:
        raise ValueError("'price' must not be supplied for MARKET orders.")

    return None


def validate_order_params(symbol: str, side: str, order_type: str, quantity: float, price=None):
    """
    Run all validators together and return a normalised dict of
    order parameters ready to send to the API layer.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_qty,
        "price": clean_price,
    }
