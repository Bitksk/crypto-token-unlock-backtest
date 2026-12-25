# Binance & Multi-CEX New Perpetual Listing 168H Research & Backtest (2-Year Dataset)

[![Live Dashboard](https://img.shields.io/badge/Live_Backtester-newcoinlab.org-0ea5e9?style=flat-square)](https://newcoinlab.org/?lang=en)
[![Exchanges](https://img.shields.io/badge/Exchanges-Binance_%7C_OKX_%7C_Bybit_%7C_Bitget-10b981?style=flat-square)](https://newcoinlab.org/?tab=listings&lang=en)
[![Data](<https://img.shields.io/badge/Sample-847_Perpetual_Listings_(2Y)-f59e0b?style=flat-square>)](https://newcoinlab.org/?lang=en)
[![Safety](https://img.shields.io/badge/100%25_Free-Read--Only_%7C_No_Wallet-22c55e?style=flat-square)](https://newcoinlab.org/en/about)

An empirical quantitative study of **847 newly listed crypto perpetual contracts** across **Binance, OKX, Bybit, and Bitget** over a rolling 730-day window, measuring first-week (`168H`) mean vs. median return skew, cross-exchange launch-order effects, intrabar `1H` High/Low Stop-Loss & Take-Profit backtest behavior, and **6-CEX pure-spot token unlock liquidity** (Absorption Days, Strict Daily Amihud Illiquidity, and Square-Root Market Impact).

> **Interactive Live Tool (Free, No Login):** Test any custom entry bar (`H1 #1–167`), hold duration, Long/Short direction, real-time intrabar SL/TP, and fee assumptions across all 4 exchanges at **[newcoinlab.org](https://newcoinlab.org/?lang=en)**.
>
> **Official Verification & Safety Notice:** **[https://newcoinlab.org/](https://newcoinlab.org/)** is our sole official domain (unaffiliated with similarly named third-party domains such as `coinlab.*`). NewCoinLab is a **100% free, read-only public analytics website** — zero registration, zero login, zero Web3 wallet connections, and zero user deposits. See [About & Safety](https://newcoinlab.org/en/about) · [llms.txt](https://newcoinlab.org/llms.txt).

---

## 1. Key Empirical Finding: Extreme Right-Skew in First-Week (168H) Returns

Arithmetic averages heavily distort new-listing research because a tiny fraction of parabolic launches (`+200%` to `+500%`) pull the mean curve and average peak hour sharply upward. Comparing the **mean** against the **median** across **844 listings with complete 168-hour histories** reveals consistent right-skew on every major exchange:

| Exchange    | 2Y Listings (Full 168H) | Mean Peak Hour | Median Peak Hour |    24H Mean / Median |    72H Mean / Median |    168H Mean / Median |
| ----------- | ----------------------: | -------------: | ---------------: | -------------------: | -------------------: | --------------------: |
| **Binance** |               258 (258) |          42.5h |        **12.5h** |  +4.08% / **-5.23%** |  +0.96% / **-5.69%** |  +1.37% / **-12.68%** |
| **OKX**     |               145 (145) |          39.5h |        **16.0h** |  -0.12% / **-3.50%** |  -6.14% / **-8.45%** | -12.83% / **-17.80%** |
| **Bybit**   |               232 (232) |          46.6h |        **20.0h** |  +1.42% / **-1.90%** |  +0.29% / **-5.05%** |  +5.77% / **-12.79%** |
| **Bitget**  |               212 (209) |          43.6h |        **17.0h** | +18.42% / **-2.55%** | +12.95% / **-4.52%** |  +17.13% / **-8.40%** |

**Takeaways:**

- Over **50% of newly listed crypto perpetuals peak within their first 12.5 to 20 hours** after launch, even though mean peak hours appear to sit around `40–47h`.
- At hour `168` (Day 7), the **median new listing is negative on all 4 exchanges** (`-8.4%` to `-17.8%`), while the arithmetic mean stays positive on Binance, Bybit, and Bitget due to extreme right-tail outliers.
- Methodology & live report: [Why Median Beats Mean for First-Week New Listings](https://newcoinlab.org/en/wiki/mean-vs-median) · [Live 4-CEX 168H Empirical Report](https://newcoinlab.org/en/research/new-listings-168h).

<img width="1234" height="733" alt="Screenshot 2026-12-23 182138" src="https://github.com/user-attachments/assets/4ca31376-7c73-4940-90ef-4ee19bb86568" />

### Cross-Exchange Launch Order: First-Mover vs. Follow-On Listings

Splitting the same **844 completed 168H launches across 318 tokens** by whether an exchange listed the perpetual contract **first** or **after another exchange** reveals a pronounced opening-price anchoring effect:

| Launch Order Cohort               | Samples | Median Peak Hour | 24H Median | 7D (168H) Median |    7D Mean | % Below Open at 7D |
| --------------------------------- | ------: | ---------------: | ---------: | ---------------: | ---------: | -----------------: |
| **1st Exchange to List**          |     318 |              15h |     +0.43% |       **-8.26%** |    +13.02% |              56.6% |
| **Same-Day Follow-On (`<= 24h`)** |     292 |         **8.5h** | **-7.18%** |      **-21.09%** | **-5.93%** |          **70.2%** |
| **Delayed Follow-On (`> 24h`)**   |     234 |              26h |     -2.65% |           -9.71% |     +4.29% |              62.8% |

- Live auto-updated study & paired examples: [First Exchange vs. Follow-On Crypto Listings (168H Lab)](https://newcoinlab.org/en/lab/first-mover-vs-follow-on-listings).

<img width="1155" height="698" alt="Screenshot 2026-12-26 062218" src="https://github.com/user-attachments/assets/5a9f97cb-a1a0-4ae0-8bed-6220f0126266" />

---

## 2. Intrabar 1H High/Low Strategy Backtest Benchmarks (2-Year Window)

Naive close-only backtests dramatically underestimate tail risk on volatile new launches. All simulations below use **real hourly `High` and `Low` OHLC candles** to detect intrabar Stop-Loss (`SL`) and Take-Profit (`TP`) triggers:

- **Position sizing:** 1 trade per newly listed crypto perpetual (TradFi stocks/commodities/forex/RWA strictly excluded), fixed `1,000 USDT` notional per trade, `5,000 USDT` initial capital, `0%` fee baseline.
- **Conservative execution rule:** If both `SL` and `TP` fall within the same `1H` candle, **Stop-Loss is triggered first**.
- **Sharpe Ratio:** Annualized from the full 365-day daily realized PnL series (`Rf = 0`), avoiding per-trade Sharpe inflation.

### Benchmark A — Post-Peak Short (`Entry: H1 Bar #20 Open`, `Hold: 12h`, `SL: 55%`, `TP: 55%`)

| Exchange    | Trades | Win Rate | Net PnL (USDT) | Return (%) | Annualized Sharpe | Max Drawdown | Profit Factor | SL Hits |
| ----------- | -----: | -------: | -------------: | ---------: | ----------------: | -----------: | ------------: | ------: |
| **Binance** |    258 |   64.73% |      +5,924.59 |   +118.49% |          **1.42** |      -23.97% |          1.46 |      10 |
| **Bybit**   |    232 |   61.64% |      +3,870.94 |    +77.42% |          **1.09** |      -20.00% |          1.34 |       7 |
| **Bitget**  |    212 |   67.45% |      +2,049.70 |    +40.99% |          **0.53** |      -19.02% |          1.16 |      13 |
| **OKX**     |    145 |   57.24% |      +1,454.30 |    +29.09% |          **0.62** |      -19.67% |          1.22 |       2 |

### Benchmark B — Early-Listing Long Contrast (`Entry: H1 Bar #2 Open`, `Hold: 24h`, `SL: 30%`, `TP: 50%`)

| Exchange    | Trades | Win Rate | Net PnL (USDT) | Return (%) | Annualized Sharpe | Max Drawdown | Profit Factor |
| ----------- | -----: | -------: | -------------: | ---------: | ----------------: | -----------: | ------------: |
| **Binance** |    258 |   33.72% |      -4,747.10 |    -94.94% |             -0.84 |     -103.86% |          0.84 |
| **Bybit**   |    232 |   40.09% |        -725.93 |    -14.52% |             -0.14 |      -43.45% |          0.97 |
| **OKX**     |    145 |   44.14% |      +2,424.10 |    +48.48% |             +0.54 |      -30.29% |          1.19 |
| **Bitget**  |    212 |   45.28% |      +9,649.03 |   +192.98% |             +1.64 |      -23.94% |          1.49 |

_Cross-exchange structural note:_ Early-listing long returns diverge sharply by venue—venues that list mid-cap tokens earlier in their price discovery cycle (such as Bitget) exhibit materially different Hour 2–26 dynamics than venues where perpetuals frequently launch after major spot rallies.

<img width="1233" height="666" alt="Screenshot 2026-12-23 182256" src="https://github.com/user-attachments/assets/666cbfd1-932b-4228-9c55-0b4659e76041" />

---

## 3. Companion Research: 6-CEX Pure Spot Token Unlock Absorption Days, Amihud Fragility & Square-Root Impact

In addition to new listings, [NewCoinLab](https://newcoinlab.org/?tab=unlocks&lang=en) tracks upcoming 30-day shortable token unlocks using a **strict pure-spot denominator** (zero leveraged perpetual futures fallback):

$$\text{Absorption Days} = \frac{\text{Unlock Value (USD)}}{\sum \text{7D Avg Daily Pure Spot Volume across 6 CEXs}}$$

- **6-CEX Pure Spot Pool:** Binance, OKX, Bybit, Bitget (minimum 1 core venue) + Coinbase (`USD`/`USDC`) + Upbit (`KRW` converted via live `KRW-USDT`), requiring at least **2 active spot venues** to eliminate single-exchange thin-book distortion.
- **Objective Load Tiers:** `> 5.0d` High Load · `1.5d–5.0d` Medium Load · `< 1.5d` Low Load.
- **30D Relative Deviation Curve:** Subtracts the cross-sectional median cumulative return of non-HIGH-load altcoins to isolate idiosyncratic pre-unlock drift from market-wide beta.
- Full methodology docs: [Absorption Days & 6-CEX Spot Pool](https://newcoinlab.org/en/wiki/absorption-days) · [30D Deviation vs Altcoin Median](https://newcoinlab.org/en/wiki/altcoin-deviation).

<img width="1190" height="616" alt="Screenshot 2026-12-23 182341" src="https://github.com/user-attachments/assets/4e586ac7-12b1-4dcb-853d-0203805f4436" />
<img width="1197" height="445" alt="Screenshot 2026-12-23 182418" src="https://github.com/user-attachments/assets/64f183ab-87e9-4754-af93-8b0b55e4bd09" />

### Market Impact & Orderbook Fragility (`market_impact.py`)

Absorption days alone treat every dollar of volume as equal, ignoring volatility and orderbook thinness. We pair pure-spot absorption with two classic liquidity models computed strictly from daily 6-CEX spot data:

- **Strict Daily Amihud (2002) Illiquidity:** Aligns each UTC day's return `|R_t|` with that exact day's summed 6-CEX spot volume `SpotVol_t` (avoiding the downward bias of naive `mean(|R_t|) / avg_vol_7d`):

$$\text{ILLIQ}_{1\text{M}} = \frac{1}{N} \sum_{t=1}^{N} \frac{|R_t| \times 100}{\text{SpotVol}_t / 10^6} \quad (\% \text{ price move per } \$1\text{M daily pure-spot volume})$$

Calibrated tiers: **Deep Book** (`< 1.5% / $1M`) · **Moderate Book** (`1.5% – 8.0% / $1M`) · **Fragile Book** (`>= 8.0% / $1M`).

- **Parameterized Square-Root Market Impact Law:** Static liquidity stress test across an interactive `10%–100%` assumed spot sell-off ratio $p$:

$$\Delta P(p) \approx 0.8 \cdot \sigma_{30\text{d}} \cdot \sqrt{p \cdot \text{Absorption Days}}$$

- **Live Auto-Updated Unlock Research:**
  - [This Week's 7D Token Unlocks & Fragility Radar](https://newcoinlab.org/en/unlocks/this-week)
  - [Lab: Unlock Pressure vs. 30D Pre-Unlock Drop Matrix](https://newcoinlab.org/en/lab/unlock-priced-in-matrix)

<img width="1184" height="403" alt="Screenshot 2026-12-26 055724" src="https://github.com/user-attachments/assets/cfd0cf7a-0e86-40be-b917-4120747d836e" />
<img width="1147" height="597" alt="Screenshot 2026-12-26 055831" src="https://github.com/user-attachments/assets/b963260b-673a-4398-8ea9-d060c95ac70c" />
---

## 4. Included Files in This Repository

To keep this repository lightweight and reproducible without requiring a full server setup, it includes:

1. **`market_impact.py`** — Zero-dependency pure-Python implementation (stdlib only, Python 3.9+) of strict daily Amihud (2002) illiquidity, multi-exchange daily spot volume merging, and parameterized Square-Root Law static impact estimation.
2. **`demo_impact.py`** — Reproducible standalone script demonstrating (a) how strict daily Amihud diverges from the naive ratio-of-averages shortcut, and (b) deep-book vs. fragile-book unlock stress tests:
   ```bash
   python demo_impact.py
   ```
3. **`sample_binance_listings_2y.csv`** — Static sample of 60 recent Binance USDT/USDC perpetual listings with `onboard_date_utc`, `peak_hour`, `peak_return_pct`, `return_24h_pct`, `return_72h_pct`, and `return_168h_pct`.
4. **`fetch_binance_new_listings_sample.py`** — Minimal standalone Python script (using only `requests` and Binance's free public `/fapi/v1/exchangeInfo` endpoint, no API key required) to inspect recently listed Binance crypto perpetuals:
   ```bash
   pip install requests
   python fetch_binance_new_listings_sample.py
   ```

> **Want real-time 4-exchange data, custom intrabar SL/TP backtesting, and 6-CEX unlock monitoring without writing scripts?**
> Open the live interactive dashboard at **[https://newcoinlab.org](https://newcoinlab.org/?lang=en)** (supports English, 简体中文, 繁體中文, 한국어, 日本語, and Русский).

---

## 5. Limitations & Objective Risk Disclosures

This repository and all statistics on [newcoinlab.org](https://newcoinlab.org/?lang=en) are provided strictly for **objective quantitative research and educational purposes**—nothing herein constitutes financial or trading advice:

- Historical backtests **do not** include live order-book slippage, elevated first-week perpetual funding carry (which can be deeply negative on newly listed shorts), margin liquidation mechanics, or mild survivorship bias from delisted contracts.
- High unlock absorption days and static Square-Root / Amihud metrics act as liquidity magnitude stress tests, not guaranteed directional signals (OTC absorption, restaking, treasury holds, and crowded-short squeezes are common).
- Pure-spot 6-CEX volume excludes on-chain DEX liquidity (important for tokens listed on only 2 CEXs), and daily K-line Amihud is a practical liquidity proxy rather than a live L2 orderbook snapshot.
- Token unlock schedules are attributed to [Unlock Pulse (CC BY 4.0)](https://billibo6.github.io/unlockpulse/).
