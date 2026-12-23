#!/usr/bin/env python3
"""
Minimal Educational Sample Script: Fetch Recent Binance Crypto Perpetual Listings.
No API key required (uses public Binance Futures exchangeInfo endpoint).

For full 2-year 4-exchange (Binance/OKX/Bybit/Bitget) 168H curves, intrabar High/Low
SL/TP backtesting, and 6-CEX pure-spot token unlock absorption days, visit:
https://newcoinlab.org/?lang=en
"""

from __future__ import annotations

from datetime import datetime, timezone
import sys
import requests

BINANCE_FAPI_EXCHANGE_INFO = "https://fapi.binance.com/fapi/v1/exchangeInfo"
LOOKBACK_DAYS = 90


def fetch_recent_binance_perps(lookback_days: int = LOOKBACK_DAYS) -> list[dict]:
    resp = requests.get(BINANCE_FAPI_EXCHANGE_INFO, timeout=15)
    if resp.status_code == 451:
        raise RuntimeError("HTTP 451: Binance Futures API is geo-restricted from this IP.")
    resp.raise_for_status()
    payload = resp.json()

    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    cutoff_ms = now_ms - lookback_days * 86400 * 1000

    rows = []
    for sym in payload.get("symbols", []):
        if (
            sym.get("contractType") == "PERPETUAL"
            and sym.get("status") == "TRADING"
            and sym.get("quoteAsset") in ("USDT", "USDC")
        ):
            onboard_ms = int(sym.get("onboardDate") or 0)
            if cutoff_ms <= onboard_ms <= now_ms:
                rows.append(
                    {
                        "symbol": sym["symbol"],
                        "base": sym["baseAsset"],
                        "quote": sym["quoteAsset"],
                        "onboard_ms": onboard_ms,
                        "onboard_utc": datetime.fromtimestamp(
                            onboard_ms / 1000.0, tz=timezone.utc
                        ).strftime("%Y-%m-%d %H:%M UTC"),
                    }
                )

    rows.sort(key=lambda x: x["onboard_ms"], reverse=True)
    return rows


if __name__ == "__main__":
    try:
        items = fetch_recent_binance_perps(LOOKBACK_DAYS)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(items)} Binance USDT/USDC perpetual listings in the past {LOOKBACK_DAYS} days:\n")
    print(f"{'Symbol':<18} {'Base':<10} {'Quote':<6} {'Onboard Time (UTC)'}")
    print("-" * 58)
    for it in items[:30]:
        print(f"{it['symbol']:<18} {it['base']:<10} {it['quote']:<6} {it['onboard_utc']}")

    print("\nLive 2-Year Intrabar SL/TP Backtester & 6-CEX Unlock Tracker -> https://newcoinlab.org/?lang=en")
