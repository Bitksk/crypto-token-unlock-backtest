#!/usr/bin/env python3
"""
Reproducible zero-dependency demo for NewCoinLab's `market_impact.py`.

Demonstrates:
1. Why strict daily Amihud (2002) `(1/N) * sum(|R_t| / Vol_t)` captures thin-book
   risk that the naive shortcut `mean(|R_t|) / mean(Vol_t)` misses.
2. Side-by-side Square-Root Market Impact Law calculation for a large-USD deep-book
   unlock vs. a smaller-USD fragile-book unlock.
"""

from statistics import mean
from market_impact import (
    compute_market_impact,
    estimate_sqrt_impact_pct,
    fmt_amihud,
    merge_daily_spot_volumes,
)


def demo_exact_vs_naive_amihud() -> None:
    print("=== 1. Strict Daily Amihud (2002) vs. Naive Ratio-of-Averages ===")
    dates = ["2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23"]
    # Cumulative % curve starting at 0%: daily returns are +10%, -2%, +6%
    cum_curve = [0.0, 10.0, 7.8, 14.268]

    # Sum daily pure-spot volumes across two exchanges on identical UTC dates
    ex_a_vols = {"2026-12-21": 250_000, "2026-12-22": 1_000_000, "2026-12-23": 350_000}
    ex_b_vols = {"2026-12-21": 250_000, "2026-12-22": 500_000,   "2026-12-23": 150_000}
    merged_daily = merge_daily_spot_volumes([ex_a_vols, ex_b_vols])
    avg_daily_vol = mean(merged_daily.values())

    exact = compute_market_impact(
        coin_cum_curve=cum_curve,
        avg_daily_vol_7d=avg_daily_vol,
        absorption_days=4.0,
        curve_dates=dates,
        daily_spot_vols=merged_daily,
    )
    naive = compute_market_impact(
        coin_cum_curve=cum_curve,
        avg_daily_vol_7d=avg_daily_vol,
        absorption_days=4.0,
    )

    print(f"Merged daily spot vols (USD): {merged_daily}")
    print(f"Strict daily Amihud ({exact['amihud_method']}): {fmt_amihud(exact['amihud_per_1m_pct'])}  [{exact['fragility_level']}]")
    print(f"Naive shortcut      ({naive['amihud_method']}): {fmt_amihud(naive['amihud_per_1m_pct'])}  [{naive['fragility_level']}]")
    print("-> Notice how one high-volume quiet day makes the naive shortcut understate book fragility.\n")


def demo_deep_vs_fragile_unlock() -> None:
    print("=== 2. Square-Root Market Impact: Deep Book vs. Fragile Book ===")
    cases = [
        {
            "name": "Deep-Book Unlock (~$5.4M across 6 CEXs)",
            "sigma_30d_pct": 6.9,
            "absorption_days": 0.42,
        },
        {
            "name": "Fragile-Book Unlock (~$1.16M across 2 CEXs)",
            "sigma_30d_pct": 10.03,
            "absorption_days": 6.64,
        },
    ]
    ratios = [0.10, 0.20, 0.50, 1.00]
    for c in cases:
        print(f"{c['name']} | sigma={c['sigma_30d_pct']}% | absorption={c['absorption_days']}d")
        row = "  " + " | ".join(
            f"{int(p * 100)}% sell -> -{estimate_sqrt_impact_pct(c['sigma_30d_pct'], c['absorption_days'], p):.1f}%"
            for p in ratios
        )
        print(row)


if __name__ == "__main__":
    demo_exact_vs_naive_amihud()
    demo_deep_vs_fragile_unlock()
