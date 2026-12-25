#!/usr/bin/env python3
"""
NewCoinLab - Market Impact (Square-Root Law) & Strict Daily Amihud Illiquidity Engine (SoC)

Zero-dependency pure-Python implementation:

1. Square-Root Market Impact Law (institutional static impact model):
       DeltaP(p) ~= Y * sigma * sqrt((p * UnlockUSD) / V_spot)
                  = Y * sigma * sqrt(p * AbsorptionDays)
   - Y = 0.8 (standard crypto spot orderbook empirical coefficient)
   - sigma = 30-day daily simple return standard deviation (%)
   - p in [0.10, 1.00] = assumed sell-off ratio of unlocked tokens (default 20%)

2. Strict Daily Amihud Illiquidity Score (Amihud, 2002):
       ILLIQ = (1 / N) * sum_{t=1..N}( |R_t| / Volume_t )
   - Expressed cleanly in "% price move per $1M daily 6-CEX pure spot volume"
     (i.e. ILLIQ * 10^8, since |R_t|*100 is % and Volume_t/10^6 is $M).
   - Uses exact date-aligned daily spot dollar volumes summed across all available
     CEXs on day t (`amihud_method = "exact_daily"`).
   - Gracefully falls back to `mean(|R_t|) / avg_daily_vol_7d` ONLY for legacy rows
     before daily volumes are populated (`amihud_method = "approx_7d_avg"`).
   - Tiers calibrated on live 6-CEX altcoin universe:
       DEEP     (< 1.5% / $1M)  : thick orderbook
       MODERATE (1.5 - 8.0%)    : medium liquidity
       FRAGILE  (>= 8.0% / $1M) : thin / fragile orderbook
"""

from __future__ import annotations

import json
import math
from statistics import mean, stdev
from typing import Any, Dict, Iterable, List, Optional, Tuple

IMPACT_COEFF_Y = 0.8
MAX_IMPACT_PCT = 95.0

AMIHUD_DEEP_MAX = 1.5
AMIHUD_FRAGILE_MIN = 8.0

FRAGILITY_LABELS: Dict[str, Dict[str, str]] = {
    "zh-cn": {"FRAGILE": "盘口较脆", "MODERATE": "流动性中等", "DEEP": "盘口较厚"},
    "zh-tw": {"FRAGILE": "盤口較脆", "MODERATE": "流動性中等", "DEEP": "盤口較厚"},
    "en": {"FRAGILE": "Fragile Book", "MODERATE": "Moderate Book", "DEEP": "Deep Book"},
    "ko": {"FRAGILE": "호가 얇음(취약)", "MODERATE": "유동성 보통", "DEEP": "호가 두꺼움"},
    "ja": {"FRAGILE": "板が薄い(脆弱)", "MODERATE": "流動性中程度", "DEEP": "板が厚い"},
    "ru": {"FRAGILE": "Тонкий стакан", "MODERATE": "Средняя ликв.", "DEEP": "Глубокий стакан"},
}


def parse_daily_vols_json(raw: Any) -> Dict[str, float]:
    """Safely parse JSON string or dict mapping UTC date ('YYYY-MM-DD' or 'MM-DD') -> USD vol."""
    if isinstance(raw, dict):
        src = raw
    elif isinstance(raw, str) and raw.strip():
        try:
            src = json.loads(raw)
        except ValueError:
            return {}
    else:
        return {}
    if not isinstance(src, dict):
        return {}
    out: Dict[str, float] = {}
    for k, v in src.items():
        if not k:
            continue
        try:
            fv = float(v)
        except (TypeError, ValueError):
            continue
        if fv > 0:
            out[str(k)] = fv
    return out


def merge_daily_spot_volumes(vol_maps: Iterable[Dict[str, float]]) -> Dict[str, float]:
    """
    Sum daily spot USD volumes across multiple exchanges on identical UTC dates.
    Keys are normalized to 'YYYY-MM-DD' when present; lookup also supports 'MM-DD'.
    """
    merged: Dict[str, float] = {}
    for vm in vol_maps:
        if not vm:
            continue
        for d_key, vol in vm.items():
            if vol > 0:
                merged[d_key] = round(merged.get(d_key, 0.0) + float(vol), 2)
    return merged


def _build_date_aligned_returns(
    curve: Optional[Iterable[Any]],
    curve_dates: Optional[Iterable[str]] = None,
) -> List[Tuple[Optional[str], float]]:
    """
    Recover (date_str, daily_simple_return_decimal) pairs aligned to `curve_dates`.
    Preserves exact index alignment even when leading curve entries are None.
    """
    if not curve:
        return []
    raw_curve = list(curve)
    dates_list = list(curve_dates) if curve_dates else []
    has_dates = len(dates_list) == len(raw_curve)

    pairs: List[Tuple[Optional[str], float]] = []
    prev_val: Optional[float] = None
    for idx, val in enumerate(raw_curve):
        if val is None:
            prev_val = None
            continue
        try:
            curr_val = float(val)
        except (TypeError, ValueError):
            prev_val = None
            continue
        if prev_val is not None:
            prev_factor = 1.0 + prev_val / 100.0
            curr_factor = 1.0 + curr_val / 100.0
            if prev_factor > 1e-6 and curr_factor > 0:
                r = (curr_factor / prev_factor) - 1.0
                if -0.95 < r < 5.0:
                    d_lbl = str(dates_list[idx]) if has_dates else None
                    pairs.append((d_lbl, r))
        prev_val = curr_val
    return pairs


def compute_daily_returns_from_cum_curve(curve: Optional[Iterable[Any]]) -> List[float]:
    """Recover daily simple returns (decimal, e.g. 0.05 = +5%) from a cumulative % curve."""
    return [r for _, r in _build_date_aligned_returns(curve)]


def classify_fragility(amihud_per_1m_pct: Optional[float]) -> Optional[str]:
    if amihud_per_1m_pct is None:
        return None
    if amihud_per_1m_pct >= AMIHUD_FRAGILE_MIN:
        return "FRAGILE"
    if amihud_per_1m_pct >= AMIHUD_DEEP_MAX:
        return "MODERATE"
    return "DEEP"


def estimate_sqrt_impact_pct(
    daily_vol_pct: Optional[float],
    absorption_days: Optional[float],
    sell_ratio: float = 0.20,
    coeff_y: float = IMPACT_COEFF_Y,
) -> Optional[float]:
    """Return positive magnitude of estimated price impact (%) for a given sell_ratio."""
    if daily_vol_pct is None or absorption_days is None:
        return None
    if daily_vol_pct <= 0 or absorption_days <= 0 or sell_ratio <= 0:
        return 0.0
    raw = coeff_y * float(daily_vol_pct) * math.sqrt(float(sell_ratio) * float(absorption_days))
    return round(min(MAX_IMPACT_PCT, raw), 2)


def compute_exact_daily_amihud(
    dated_returns: List[Tuple[Optional[str], float]],
    daily_spot_vols: Optional[Dict[str, float]],
) -> Tuple[Optional[float], int]:
    """
    Exact Amihud (2002):
        ILLIQ_1M = (1 / N) * sum_{t=1..N}( |R_t| * 100 / (Volume_t_usd / 1_000_000) )
    Matches either exact date key ('YYYY-MM-DD' or 'MM-DD') or trailing 5-char 'MM-DD'.
    """
    if not dated_returns or not daily_spot_vols:
        return None, 0

    vol_by_exact: Dict[str, float] = {}
    vol_by_md: Dict[str, float] = {}
    for dk, dv in daily_spot_vols.items():
        if dv and dv > 0:
            vol_by_exact[dk] = float(dv)
            if len(dk) >= 5:
                vol_by_md[dk[-5:]] = float(dv)

    daily_ratios: List[float] = []
    for d_lbl, r in dated_returns:
        if not d_lbl:
            continue
        vol_t = vol_by_exact.get(d_lbl)
        if vol_t is None and len(d_lbl) >= 5:
            vol_t = vol_by_md.get(d_lbl[-5:])
        if vol_t is not None and vol_t > 0:
            daily_ratios.append((abs(r) * 100.0) / (vol_t / 1_000_000.0))

    if len(daily_ratios) < 3:
        return None, len(daily_ratios)
    return round(mean(daily_ratios), 3), len(daily_ratios)


def compute_market_impact(
    coin_cum_curve: Optional[Iterable[Any]],
    avg_daily_vol_7d: Optional[float],
    absorption_days: Optional[float],
    curve_dates: Optional[Iterable[str]] = None,
    daily_spot_vols: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Compute complete Square-Root Law & Strict Daily Amihud (2002) metrics for one unlock token."""
    dated_rets = _build_date_aligned_returns(coin_cum_curve, curve_dates)
    rets = [r for _, r in dated_rets]
    vol_usd = float(avg_daily_vol_7d) if avg_daily_vol_7d and float(avg_daily_vol_7d) > 0 else None
    abs_d = float(absorption_days) if absorption_days is not None and float(absorption_days) >= 0 else None

    if len(rets) < 3:
        return {
            "daily_vol_30d_pct": None,
            "avg_abs_ret_30d_pct": None,
            "amihud_per_1m_pct": None,
            "amihud_method": None,
            "amihud_days": 0,
            "fragility_level": None,
            "impact_coeff_y": IMPACT_COEFF_Y,
            "impact_10_pct": None,
            "impact_20_pct": None,
            "impact_50_pct": None,
            "impact_100_pct": None,
        }

    daily_vol_pct = round(stdev(rets) * 100.0, 2)
    avg_abs_pct = round(mean(abs(r) for r in rets) * 100.0, 2)

    # 1. Exact Daily Amihud (2002): (1/N) * sum(|R_t| / Vol_t)
    amihud_1m, amihud_days = compute_exact_daily_amihud(dated_rets, daily_spot_vols)
    amihud_method: Optional[str] = "exact_daily" if amihud_1m is not None else None

    # 2. Graceful fallback for legacy rows before daily_vols_json has been synced
    if amihud_1m is None and vol_usd is not None and vol_usd > 0:
        amihud_1m = round(avg_abs_pct / (vol_usd / 1_000_000.0), 3)
        amihud_method = "approx_7d_avg"
        amihud_days = len(rets)

    frag_lvl = classify_fragility(amihud_1m)
    return {
        "daily_vol_30d_pct": daily_vol_pct,
        "avg_abs_ret_30d_pct": avg_abs_pct,
        "amihud_per_1m_pct": amihud_1m,
        "amihud_method": amihud_method,
        "amihud_days": amihud_days,
        "fragility_level": frag_lvl,
        "impact_coeff_y": IMPACT_COEFF_Y,
        "impact_10_pct": estimate_sqrt_impact_pct(daily_vol_pct, abs_d, 0.10),
        "impact_20_pct": estimate_sqrt_impact_pct(daily_vol_pct, abs_d, 0.20),
        "impact_50_pct": estimate_sqrt_impact_pct(daily_vol_pct, abs_d, 0.50),
        "impact_100_pct": estimate_sqrt_impact_pct(daily_vol_pct, abs_d, 1.00),
    }


def fragility_label(level: Optional[str], lang_slug: str = "en") -> str:
    if not level:
        return "--"
    pack = FRAGILITY_LABELS.get(lang_slug.lower(), FRAGILITY_LABELS["en"])
    return pack.get(level, level)


def fragility_badge_html(level: Optional[str], lang_slug: str = "en") -> str:
    if not level:
        return '<span class="text-[11px] mono text-slate-500">--</span>'
    lbl = fragility_label(level, lang_slug)
    if level == "FRAGILE":
        cls = "bg-rose-950/70 text-rose-300 border-rose-700/80"
    elif level == "MODERATE":
        cls = "bg-amber-950/60 text-amber-300 border-amber-700/70"
    else:
        cls = "bg-emerald-950/60 text-emerald-300 border-emerald-700/70"
    return f'<span class="px-2 py-0.5 rounded border text-[11px] mono font-semibold whitespace-nowrap {cls}">{lbl}</span>'


def fmt_amihud(val: Optional[float]) -> str:
    if val is None:
        return "--"
    if val >= 10:
        return f"{val:.1f}%/$1M"
    if val >= 1:
        return f"{val:.2f}%/$1M"
    return f"{val:.3f}%/$1M"
