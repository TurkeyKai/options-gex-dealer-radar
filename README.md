# Options GEX & Dealer Positioning Radar

[![CI](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Options Market Microstructure & Dealer Hedging Radar (English + 中文详解)**  
> Inspired by trending 2026 options microstructure toolkits (`gexkit`, `FlashAlpha`) — computes **Dealer Gamma Exposure (GEX)** per strike, **Zero-Gamma Flip** level (via bisection root-finding), **Call Wall (Resistance)**, **Put Wall (Support)**, and **Vanna Exposure (VEX)** from either a realistic synthetic chain or your own **CSV option chain**, with zero external dependencies and warm editorial SVG reports.  
> 参考 2026 年推特与 GitHub 最热门的期权微观结构方向：零第三方依赖计算做市商 Gamma 敞口（GEX）、**零 Gamma 翻转位（Gamma Flip）**、看涨压力墙（Call Wall）、看跌支撑墙（Put Wall）与 Vanna 敞口（VEX），支持一键导入实盘 CSV 期权链并导出暖色调 SVG 分布报告。

---

## Beginner Intuition | 新手直觉速懂

Why do options desks obsess over Dealer GEX?
- **Positive GEX Regime (正 Gamma 区间)**: Market makers are net long gamma. To stay delta-neutral, they **buy dips and sell rallies** → **suppresses intraday volatility** (sticky, mean-reverting tape).
- **Negative GEX Regime (负 Gamma 区间)**: Below the **Zero-Gamma Flip** line, dealers are net short gamma. Hedging forces them to **sell into drops and chase rallies** → **amplifies intraday swings**.
- **Call Wall / Put Wall (压力墙 / 支撑墙)**: Strikes with the largest concentrated Call GEX (overhead pin/resistance) and Put GEX (downside magnet/support).
- **Vanna Exposure (VEX)**: Measures how dealer delta hedging shifts when **Implied Volatility (IV)** drops or spikes (e.g., post-FOMC or post-earnings vol crush).

---

## Core Formulas | 核心数学公式

Under the standard dealer positioning convention (dealers net long calls `+1`, net short puts `-1`):

$$\text{GEX}_i = \text{sign}_i \cdot \Gamma_i \cdot \text{OI}_i \cdot M \cdot S^2 \cdot 0.01$$

$$\text{VEX}_i = \text{sign}_i \cdot \left(-\phi(d_1)\frac{d_2}{\sigma}\right) \cdot \text{OI}_i \cdot M \cdot S \cdot 0.01$$

where $\Gamma_i = \frac{\phi(d_1)}{S \sigma \sqrt{T}}$, $M=100$ is the contract multiplier, and $\text{GEX}_i$ represents the dollar delta hedge dealers must execute for a **1% spot move**. The **Zero-Gamma Flip** $S^*$ solves $\sum_i \text{GEX}_i(S^*) = 0$ via grid scan + 40-step bisection.

---

## Quick Start | 快速开始

### 1. Run with Built-in Realistic SPY Chain (内置仿真期权链)
```bash
PYTHONPATH=src python3 -m gex_radar --ticker SPY --spot 590 --report docs/sample_gex_report.html
```

### 2. Run with Your Own CSV Option Chain (导入实盘 CSV 期权链)
Prepare a CSV with columns `strike,dte,iv,open_interest,side` (or `maturity_years` instead of `dte`):
```csv
strike,dte,iv,open_interest,side
580,10,0.20,5000,put
600,10,0.16,6000,call
```
Then run:
```bash
PYTHONPATH=src python3 -m gex_radar --ticker SPY --spot 590 --csv my_chain.csv --report docs/my_gex.html
```

### 3. Run Unit Tests (运行单元测试)
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
