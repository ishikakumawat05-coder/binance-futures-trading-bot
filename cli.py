#!/usr/bin/env python3
"""
cli.py

Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples
--------------
Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

API credentials are read from the BINANCE_TESTNET_API_KEY and
BINANCE_TESTNET_API_SECRET environment variables (see README.md),
or can be passed explicitly with --api-key / --api-secret.
"""

from __future__ import annotations

import argparse
import os
import sys

from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import place_validated_order


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
    )
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument(
        "--price", required=False, type=float, default=None,
        help="Required for LIMIT orders; must be omitted for MARKET orders.",
    )
    parser.add_argument(
        "--api-key", required=False, default=os.environ.get("BINANCE_TESTNET_API_KEY"),
        help="Binance Futures Testnet API key (or set BINANCE_TESTNET_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret", required=False, default=os.environ.get("BINANCE_TESTNET_API_SECRET"),
        help="Binance Futures Testnet API secret (or set BINANCE_TESTNET_API_SECRET env var)",
    )
    return parser


def main(argv=None) -> int:
    logger = setup_logging()
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.api_key or not args.api_secret:
        print("ERROR: API key/secret not provided. Set BINANCE_TESTNET_API_KEY / "
              "BINANCE_TESTNET_API_SECRET env vars or pass --api-key/--api-secret.")
        return 1

    try:
        client = BinanceFuturesTestnetClient(args.api_key, args.api_secret)

        result = place_validated_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        print(result["request_summary"])
        print()
        print(result["response_summary"])
        print()
        print("SUCCESS: order placed on Binance Futures Testnet.")
        return 0

    except ValueError as exc:
        # Input validation errors
        logger.warning("Validation error: %s", exc)
        print(f"FAILED: invalid input — {exc}")
        return 1

    except (BinanceAPIException, BinanceRequestException) as exc:
        # API-level or network-level errors from Binance
        logger.error("Binance error: %s", exc)
        print(f"FAILED: Binance API error — {exc}")
        return 1

    except Exception as exc:  # noqa: BLE001 - top-level safety net for CLI
        logger.exception("Unexpected error")
        print(f"FAILED: unexpected error — {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
