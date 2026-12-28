# Options GEX & Dealer Positioning Radar

[![CI](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Options Market Microstructure & Dealer Hedging Radar (English + 中文详解)**  
> Inspired by trending 2026 options microstructure toolkits (`gexkit`, `FlashAlpha`) — computes **Dealer Gamma Exposure (GEX)** per strike, **Zero-Gamma Flip** level (via grid scan + 40-step bisection), **Call Wall (Resistance)**, **Put Wall (Support)**, and **Vanna Exposure (VEX)** from either a realistic synthetic chain or your own **CSV option chain**, with zero external dependencies and warm editorial SVG reports.  
> 参考 2026 年推特与 GitHub 最热门的期权微观结构方向：零第三方依赖计算做市商 Gamma 敞口（GEX）、**零 Gamma 翻转位（Gamma Flip）**、看涨压力墙（Call Wall）、看跌支撑墙（Put Wall）与 Vanna 敞口（VEX），支持一键导入实盘 CSV 期权链并导出暖色调 SVG 分布报告。

---

## 1. Beginner Intuition | 新手直觉速懂

Why do institutional options desks check **Dealer GEX** before the US market opens?
- **Positive GEX Regime (正 Gamma 区间 — 市场减震器)**: Market makers are net long gamma. To stay delta-neutral, they **buy dips and sell rallies** → **suppresses intraday volatility** (sticky, mean-reverting tape).
- **Negative GEX Regime (负 Gamma 区间 — 波动放大器)**: Below the **Zero-Gamma Flip** line, dealers are net short gamma. Delta-hedging forces them to **sell into drops and chase rallies** → **amplifies intraday swings**.
- **Call Wall / Put Wall (压力墙 / 支撑墙)**: Strikes holding the highest concentrated Call GEX (overhead pin/resistance) and Put GEX (downside magnet/support).
- **Vanna Exposure (VEX)**: Measures how dealer delta hedging shifts when **Implied Volatility (IV)** crushes or spikes (e.g., after FOMC or CPI).

---

## 2. Step-by-Step Calculation Walkthrough | 分步计算与原理讲解

1. **Step 1 — Load Option Chain (准备期权链)**: Each contract supplies `strike`, `maturity_years` (or `dte`), `iv`, `open_interest`, `side` (`call`/`put`), and `multiplier` (`100`).
2. **Step 2 — Compute Per-Contract GEX & VEX (按标准做市商符号约定计算敞口)**:
   Under standard positioning convention (dealers net long calls `+1`, net short puts `-1`):
   $$\text{GEX}_i = \text{sign}_i \cdot \Gamma_i \cdot \text{OI}_i \cdot M \cdot S^2 \cdot 0.01, \qquad \text{VEX}_i = \text{sign}_i \cdot \left(-\phi(d_1)\frac{d_2}{\sigma}\right) \cdot \text{OI}_i \cdot M \cdot S \cdot 0.01$$
   where $\Gamma_i = \frac{\phi(d_1)}{S\sigma\sqrt{T}}$ and $\text{GEX}_i$ gives the **dollar delta hedge per 1% spot move**.
3. **Step 3 — Locate Zero-Gamma Flip (`find_gamma_flip`)**:  
   Scans spot levels across the strike range to find where $\sum_i \text{GEX}_i(S)$ changes sign, then refines $S^*$ via **40-step bisection** to `$0.01` precision.
4. **Step 4 — Identify Call/Put Walls & Export Warm SVG Report**:  
   Aggregates net GEX per strike (`Call Wall = argmax call_gex`, `Put Wall = argmin put_gex`) and renders a warm editorial SVG profile (`docs/sample_gex_report.html`).

---

## 3. Quick Start & Python API | 快速开始与代码调用

```bash
# Run built-in realistic SPY chain & export warm SVG report
PYTHONPATH=src python3 -m gex_radar --ticker SPY --spot 590 --report docs/sample_gex_report.html

# Or import your own exported option chain CSV (columns: strike,dte,iv,open_interest,side)
PYTHONPATH=src python3 -m gex_radar --ticker QQQ --spot 515 --csv my_chain.csv --rate 0.045 --report docs/qqq_gex.html

# Verify all 6 unit tests (call/put parity, guards, Gamma Flip root accuracy, CSV loader, SVG)
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

```python
from gex_radar import build_sample_option_chain, analyze_dealer_positioning

chain = build_sample_option_chain(spot=590.0)
rep = analyze_dealer_positioning("SPY", 590.0, chain)
print(f"Regime={rep.regime} | Put Wall={rep.put_wall} | Flip={rep.gamma_flip} | Call Wall={rep.call_wall}")
```

---

## 4. Project Structure & Caveats | 目录结构与使用须知
- `src/gex_radar/engine.py`: Analytical BSM Gamma/Vanna, bisection Zero-Gamma Flip solver, CSV loader & synthetic skew chain.
- `src/gex_radar/report.py`: Warm editorial SVG per-strike GEX bar chart & summary cards (`docs/sample_gex_report.html`).
- **Caveat**: Public Open Interest cannot reveal which side of every contract dealers actually hold; the standard "+Calls / −Puts" convention is an institutional proxy that works best on index ETFs (`SPY`, `QQQ`, `SPX`).
