# NewCoinLab — Crypto Token Unlock Liquidity & New Listing 168H Methodology

Open quantitative formulas, pure-Python calculation modules, and methodology documentation powering **[NewCoinLab](https://newcoinlab.org/)** — a free, read-only cryptocurrency event-driven analytics platform.

> **Official Verification & Safety Notice**
> - **Sole Official Domain:** [https://newcoinlab.org/](https://newcoinlab.org/) (unaffiliated with similarly named third-party domains such as `coinlab.*`).
> - **100% Read-Only & Free:** No registration, no login, no KYC, no Web3 wallet connection, no seed-phrase prompts, and no user deposits.
> - **Transparency & Machine-Readable Index:** [About & Safety](https://newcoinlab.org/en/about) · [llms.txt](https://newcoinlab.org/llms.txt) · [Metrics Wiki](https://newcoinlab.org/en/wiki)

---

## What This Repository Covers

### 1. 6-CEX Pure Spot Token Unlock Absorption Days
Headline unlock dollar numbers often mislead because perpetual futures volume is heavily leveraged and inflated relative to actual spot demand.

NewCoinLab measures spot absorption pressure using **pure spot 7-day average daily USD turnover summed across 6 major exchanges** (**Binance, OKX, Bybit, Bitget, Coinbase, Upbit**), requiring **at least 2 spot venues** to qualify for the main leaderboard:

$$\text{Absorption Days} = \frac{\text{Unlock USD}}{\sum_{i \in \text{6 CEXs}} \text{SpotAvgDailyVol}_{7\text{d}, i}}$$

- **High Load:** `> 5.0 days`
- **Medium Load:** `1.5 – 5.0 days`
- **Low Load:** `< 1.5 days`

### 2. Strict Daily Amihud (2002) Illiquidity (`market_impact.py`)
Rather than approximating liquidity with a ratio of averages (`mean(|R_t|) / mean(Vol_t)` — which allows single high-volume days to mask fragile low-volume days), we compute strict date-aligned daily Amihud illiquidity across the summed 6-CEX daily spot volume series:

$$\text{ILLIQ}_{1\text{M}} = \frac{1}{N} \sum_{t=1}^{N} \frac{|R_t| \times 100}{\text{SpotVol}_t / 10^6} \quad (\% \text{ price move per } \$1\text{M daily spot volume})$$

Calibrated tiers on the 6-CEX altcoin universe:
- **Deep Book:** `< 1.5% / $1M`
- **Moderate Book:** `1.5% – 8.0% / $1M`
- **Fragile Book:** `>= 8.0% / $1M`

### 3. Parameterized Square-Root Market Impact Law (`market_impact.py`)
Because actual recipient sell-through is unknown ahead of an unlock, static price impact is modeled as a function of an assumed spot sell-off ratio $p \in [10\%, 100\%]$:

$$\Delta P(p) \approx Y \cdot \sigma_{30\text{d}} \cdot \sqrt{p \cdot \text{Absorption Days}}$$

where $Y = 0.8$ (empirical crypto spot orderbook coefficient) and $\sigma_{30\text{d}}$ is the 30-day daily simple return standard deviation (%). Output is capped at `95.0%` and strictly represents a **static liquidity stress test**, not a price forecast.

### 4. 2-Year 4-CEX New Perpetual Listing 168H Study & First-Mover Effect
Across **840+ completed 168-hour perpetual futures launches** on **Binance, OKX, Bybit, and Bitget** (trailing 730 days, non-crypto stock/commodity RWAs excluded), each listing is normalized to `0%` at its 1st hourly open price (`t = 0h`).

Cross-exchange launch-order snapshot (844 launches across 318 tokens):

| Launch Order Cohort | Samples | Median Peak Hour | 24H Median | 7D (168H) Median | 7D Mean | % Below Open at 7D |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1st Exchange to List** | 318 | 15h | +0.43% | **-8.26%** | +13.02% | 56.6% |
| **Same-Day Follow-On (`<= 24h`)** | 292 | **8.5h** | **-7.18%** | **-21.09%** | **-5.93%** | **70.2%** |
| **Delayed Follow-On (`> 24h`)** | 234 | 26h | -2.65% | -9.71% | +4.29% | 62.8% |

---

## Quick Start (Pure Python, Zero Dependencies)

Requires **Python 3.9+** (standard library only — no `pandas`, no `numpy`):

```bash
python demo_impact.py
```

Key module included:
- [`market_impact.py`](./market_impact.py) — Zero-dependency implementation of strict daily Amihud (2002) illiquidity, 6-CEX daily spot volume merging, and Square-Root Law static impact estimation.
- [`demo_impact.py`](./demo_impact.py) — Reproducible example demonstrating (1) why strict daily Amihud differs from the naive ratio-of-averages shortcut, and (2) how a smaller USD unlock on a fragile book produces a much higher static impact than a larger USD unlock on a deep book.

---

## Live Auto-Updated Pages on NewCoinLab

| Resource | English | 简体中文 |
| :--- | :--- | :--- |
| **Interactive Quant Dashboard** | [newcoinlab.org/?lang=en](https://newcoinlab.org/?lang=en) | [newcoinlab.org/?lang=zh-CN](https://newcoinlab.org/?lang=zh-CN) |
| **This Week's 7D Token Unlocks & Fragility Radar** | [/en/unlocks/this-week](https://newcoinlab.org/en/unlocks/this-week) | [/zh-cn/unlocks/this-week](https://newcoinlab.org/zh-cn/unlocks/this-week) |
| **2-Year 4-CEX New Listings 168H Empirical Report** | [/en/research/new-listings-168h](https://newcoinlab.org/en/research/new-listings-168h) | [/zh-cn/research/new-listings-168h](https://newcoinlab.org/zh-cn/research/new-listings-168h) |
| **Lab: Unlock Pressure vs. 30D Pre-Unlock Drop** | [/en/lab/unlock-priced-in-matrix](https://newcoinlab.org/en/lab/unlock-priced-in-matrix) | [/zh-cn/lab/unlock-priced-in-matrix](https://newcoinlab.org/zh-cn/lab/unlock-priced-in-matrix) |
| **Lab: First-Mover vs. Follow-On Listings (168H)** | [/en/lab/first-mover-vs-follow-on-listings](https://newcoinlab.org/en/lab/first-mover-vs-follow-on-listings) | [/zh-cn/lab/first-mover-vs-follow-on-listings](https://newcoinlab.org/zh-cn/lab/first-mover-vs-follow-on-listings) |
| **Metrics Wiki & Methodology** | [/en/wiki](https://newcoinlab.org/en/wiki) | [/zh-cn/wiki](https://newcoinlab.org/zh-cn/wiki) |
| **Official About & Safety Verification** | [/en/about](https://newcoinlab.org/en/about) | [/zh-cn/about](https://newcoinlab.org/zh-cn/about) |

---

## Data Sources, Limitations & Disclaimer

- **Market Data:** Public REST APIs of Binance, OKX, Bybit, Bitget, Coinbase, and Upbit.
- **Unlock Schedule Attribution:** [Unlock Pulse](https://billibo6.github.io/unlockpulse/) (CC BY 4.0).
- **Limitations:**
  - Unlocks do not guarantee spot selling (OTC transfers, restaking, treasury holds, or perp pre-hedging can reduce or eliminate direct spot pressure).
  - Pure-spot absorption excludes on-chain DEX liquidity (important for tokens listed on only 2 CEXs).
  - Backtests exclude slippage, funding fees, liquidation mechanics, and delisted-contract survivorship bias.
- **Disclaimer:** Strictly objective historical statistics and static liquidity stress tests for research purposes only — **not financial or investment advice**.
