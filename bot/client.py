"""
client.py

Thin wrapper around the Binance Futures Testnet REST API.

Uses python-binance's Client with the futures testnet base URL so that
all requests/responses/errors can be logged uniformly in one place,
independent of the CLI layer.
"""

from __future__ import annotations

import logging
from typing import Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"

logger = logging.getLogger("trading_bot.client")


class BinanceFuturesTestnetClient:
    """
    Wraps python-binance's Client, pinned to the Futures Testnet, and
    logs every outgoing request and incoming response/error.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("Both api_key and api_secret are required.")

        self._client = Client(api_key, api_secret, testnet=True)
        # Belt-and-braces: python-binance's testnet flag already points
        # futures endpoints at testnet.binancefuture.com, but we assert
        # it explicitly so the base URL is never ambiguous.
        self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

        logger.debug("Initialised BinanceFuturesTestnetClient against %s", FUTURES_TESTNET_BASE_URL)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Place a MARKET or LIMIT order on Binance Futures Testnet.

        Raises
        ------
        BinanceAPIException, BinanceRequestException
            Propagated from python-binance on API/network failure.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        logger.info("Submitting order request: %s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("Order response received: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Binance API error while placing order %s: %s", params, exc)
            raise
        except Exception as exc:  # network/unexpected errors
            logger.error("Unexpected error while placing order %s: %s", params, exc)
            raise

    def get_order_status(self, symbol: str, order_id: int) -> dict:
        """Fetch the latest status of a previously placed order."""
        logger.info("Fetching order status for symbol=%s order_id=%s", symbol, order_id)
        try:
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.info("Order status response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Binance API error while fetching order status: %s", exc)
            raise
