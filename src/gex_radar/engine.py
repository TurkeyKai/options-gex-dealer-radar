"""Dealer Gamma Exposure (GEX), Vanna Exposure (VEX), Call/Put Walls & Gamma Flip solver."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Sequence

OptionSide = Literal["call", "put"]
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)


@dataclass(frozen=True)
class OptionContract:
    """Single listed option contract in an options chain."""

    strike: float
    maturity_years: float
    iv: float
    open_interest: int
    side: OptionSide
    multiplier: int = 100


@dataclass(frozen=True)
class StrikeProfile:
    """Aggregated dealer GEX and VEX at a single strike."""

    strike: float
    call_gex: float
    put_gex: float
    net_gex: float
    net_vex: float


@dataclass
class GEXReport:
    """Full dealer positioning profile across an options chain."""

    ticker: str
    spot: float
    total_net_gex: float
    total_net_vex: float
    regime: str
    call_wall: float
    put_wall: float
    gamma_flip: float | None
    profiles: list[StrikeProfile]


def _norm_pdf(x: float) -> float:
    return _INV_SQRT_2PI * math.exp(-0.5 * x * x)


def contract_gex_and_vex(
    spot: float,
    contract: OptionContract,
    rate: float = 0.045,
) -> tuple[float, float]:
    """Compute notional dealer Gamma Exposure (per 1% spot move) and Vanna Exposure.

    Standard dealer convention: dealers are net long calls (+) and net short puts (-),
    so positive GEX dampens intraday volatility while negative GEX amplifies moves.
    """
    t = contract.maturity_years
    sig = contract.iv
    if spot <= 0 or contract.strike <= 0 or t <= 0 or sig <= 0 or contract.open_interest <= 0:
        return 0.0, 0.0

    sqrt_t = math.sqrt(t)
    d1 = (math.log(spot / contract.strike) + (rate + 0.5 * sig * sig) * t) / (sig * sqrt_t)
    d2 = d1 - sig * sqrt_t
    pdf = _norm_pdf(d1)

    gamma = pdf / (spot * sig * sqrt_t)
    vanna = -pdf * (d2 / sig)

    sign = 1.0 if contract.side == "call" else -1.0
    # Dollar delta change per 1% spot move
    gex = sign * gamma * contract.open_interest * contract.multiplier * (spot ** 2) * 0.01
    vex = sign * vanna * contract.open_interest * contract.multiplier * spot * 0.01
    return gex, vex


def _net_gex_at_spot(spot: float, chain: Sequence[OptionContract], rate: float) -> float:
    return sum(contract_gex_and_vex(spot, c, rate=rate)[0] for c in chain)


def find_gamma_flip(
    spot: float,
    chain: Sequence[OptionContract],
    rate: float = 0.045,
) -> float | None:
    """Locate the Zero-Gamma (Gamma Flip) spot price where dealer Net GEX crosses zero."""
    strikes = sorted({c.strike for c in chain})
    if len(strikes) < 2:
        return None
    lo_s, hi_s = strikes[0], strikes[-1]
    grid_n = 60
    step = (hi_s - lo_s) / grid_n
    prev_s = lo_s
    prev_g = _net_gex_at_spot(prev_s, chain, rate)

    for k in range(1, grid_n + 1):
        curr_s = lo_s + k * step
        curr_g = _net_gex_at_spot(curr_s, chain, rate)
        if prev_g * curr_g <= 0:
            # Refine via bisection
            a, b, ga = prev_s, curr_s, prev_g
            for _ in range(40):
                mid = 0.5 * (a + b)
                gm = _net_gex_at_spot(mid, chain, rate)
                if ga * gm <= 0:
                    b = mid
                else:
                    a, ga = mid, gm
            return round(0.5 * (a + b), 2)
        prev_s, prev_g = curr_s, curr_g
    return None


def analyze_dealer_positioning(
    ticker: str,
    spot: float,
    chain: Sequence[OptionContract],
    rate: float = 0.045,
) -> GEXReport:
    """Compute per-strike GEX/VEX profile, Call Wall, Put Wall, and Gamma Flip."""
    if not chain:
        raise ValueError("Options chain must contain at least one contract.")
    if spot <= 0:
        raise ValueError("Spot price must be positive.")

    by_strike: dict[float, list[float]] = {}
    for c in chain:
        gex, vex = contract_gex_and_vex(spot, c, rate=rate)
        acc = by_strike.setdefault(c.strike, [0.0, 0.0, 0.0])
        if c.side == "call":
            acc[0] += gex
        else:
            acc[1] += gex
        acc[2] += vex

    profiles = [
        StrikeProfile(
            strike=k,
            call_gex=vals[0],
            put_gex=vals[1],
            net_gex=vals[0] + vals[1],
            net_vex=vals[2],
        )
        for k, vals in sorted(by_strike.items())
    ]

    total_gex = sum(p.net_gex for p in profiles)
    total_vex = sum(p.net_vex for p in profiles)
    call_wall = max(profiles, key=lambda p: p.call_gex).strike
    put_wall = min(profiles, key=lambda p: p.put_gex).strike
    flip = find_gamma_flip(spot, chain, rate=rate)
    regime = "POSITIVE GAMMA (Vol-Suppressing)" if total_gex >= 0 else "NEGATIVE GAMMA (Vol-Amplifying)"

    return GEXReport(
        ticker=ticker.upper(),
        spot=spot,
        total_net_gex=total_gex,
        total_net_vex=total_vex,
        regime=regime,
        call_wall=call_wall,
        put_wall=put_wall,
        gamma_flip=flip,
        profiles=profiles,
    )


def build_sample_option_chain(spot: float = 590.0) -> list[OptionContract]:
    """Generate a realistic SPY-style multi-strike options chain with call/put skew."""
    chain: list[OptionContract] = []
    strikes = [spot + offset for offset in range(-45, 50, 5)]
    for k in strikes:
        moneyness = (k - spot) / spot
        # Realistic equity skew: higher IV for downside puts
        iv = max(0.11, 0.16 - 0.65 * moneyness + 1.2 * (moneyness ** 2))
        dist = abs(k - spot)
        call_oi = int(max(800, 18000 * math.exp(-((k - (spot + 15)) ** 2) / 350.0)))
        put_oi = int(max(800, 21000 * math.exp(-((k - (spot - 20)) ** 2) / 420.0)))
        if dist < 25:
            chain.append(OptionContract(k, 5 / 252.0, iv * 1.08, int(call_oi * 0.6), "call"))
            chain.append(OptionContract(k, 5 / 252.0, iv * 1.08, int(put_oi * 0.6), "put"))
        chain.append(OptionContract(k, 21 / 252.0, iv, call_oi, "call"))
        chain.append(OptionContract(k, 21 / 252.0, iv, put_oi, "put"))
    return chain


def load_chain_from_csv(path: str | Path) -> list[OptionContract]:
    """Load listed option contracts from a CSV file.

    Expected columns: strike, maturity_years (or dte), iv, open_interest, side [, multiplier].
    """
    contracts: list[OptionContract] = []
    with Path(path).open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            side_raw = (row.get("side") or "").strip().lower()
            if side_raw not in ("call", "put"):
                continue
            strike = float(row["strike"])
            if "maturity_years" in row and row["maturity_years"]:
                maturity = float(row["maturity_years"])
            elif "dte" in row and row["dte"]:
                maturity = float(row["dte"]) / 252.0
            else:
                raise ValueError("CSV must contain either 'maturity_years' or 'dte'.")
            iv = float(row["iv"])
            oi = int(float(row["open_interest"]))
            mult = int(float(row.get("multiplier") or 100))
            contracts.append(
                OptionContract(
                    strike=strike,
                    maturity_years=maturity,
                    iv=iv,
                    open_interest=oi,
                    side="call" if side_raw == "call" else "put",
                    multiplier=mult,
                )
            )
    if not contracts:
        raise ValueError(f"No valid option contracts found in {path}.")
    return contracts
