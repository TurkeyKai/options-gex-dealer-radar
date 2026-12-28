# Options GEX & Dealer Positioning Radar

[![CI](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/options-gex-dealer-radar/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Options Market Microstructure & Dealer Hedging Radar (English + 中文详解)**  
> Inspired by trending 2026 options microstructure toolkits (`gexkit`, `FlashAlpha`) — computes **Dealer Gamma Exposure (GEX)** per strike, **Zero-Gamma Flip** level, **Call Wall (Resistance)**, **Put Wall (Support)**, and **Vanna Exposure (VEX)** with zero external dependencies and warm editorial SVG reports.  
> 参考 2026 年推特与 GitHub 最热门的期权微观结构方向：零依赖计算做市商 Gamma 敞口（GEX）、**零 Gamma 翻转位（Gamma Flip）**、看涨压力墙（Call Wall）、看跌支撑墙（Put Wall）与 Vanna 敞口，并导出暖色调 SVG 分布报告。

## Beginner Intuition | 新手直觉速懂
- **Positive GEX Regime (正 Gamma 区间)**: Market makers hedge by buying dips and selling rallies → **suppresses intraday volatility** (mean-reverting tape).
- **Negative GEX Regime (负 Gamma 区间)**: Below the **Gamma Flip** line, dealers must sell into drops and chase rallies → **amplifies intraday swings**.

## Quick Start
```bash
PYTHONPATH=src python3 -m gex_radar --ticker SPY --spot 590 --report docs/sample_gex_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
