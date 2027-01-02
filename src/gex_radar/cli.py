"""CLI entrypoint for Options GEX & Dealer Positioning Radar."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import (
    analyze_dealer_positioning,
    build_sample_option_chain,
    load_chain_from_csv,
)
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_gex_via_lm_studio
from .report import render_gex_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gex-radar",
        description="Options Gamma Exposure (GEX) & Dealer Radar CLI.",
    )
    parser.add_argument("--ticker", default="SPY", help="Underlying ticker symbol (default: SPY)")
    parser.add_argument("--spot", type=float, default=590.0, help="Current underlying spot price")
    parser.add_argument("--rate", type=float, default=0.045, help="Risk-free interest rate (default: 0.045)")
    parser.add_argument("--csv", default=None, help="Optional CSV path with option chain columns")
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None, help="Optional output path for warm SVG HTML report")
    args = parser.parse_args(argv)

    chain = load_chain_from_csv(args.csv) if args.csv else build_sample_option_chain(spot=args.spot)
    rep = analyze_dealer_positioning(args.ticker, args.spot, chain, rate=args.rate)
    print(f"=== {rep.ticker} Dealer GEX Radar (Spot=${rep.spot:,.2f}) ===")
    print(f"Regime     : {rep.regime}")
    print(f"Net GEX    : ${rep.total_net_gex / 1e6:+,.2f}M per 1% move | Net VEX: ${rep.total_net_vex / 1e6:+,.2f}M")
    flip_str = f"${rep.gamma_flip:,.2f}" if rep.gamma_flip is not None else "N/A"
    print(f"Key Levels : Put Wall=${rep.put_wall:,.0f} | Gamma Flip={flip_str} | Call Wall=${rep.call_wall:,.0f}")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_gex_via_lm_studio(rep, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report:
        render_gex_html(rep, output_path=args.report, briefing=brief, used_lm_studio=live)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
