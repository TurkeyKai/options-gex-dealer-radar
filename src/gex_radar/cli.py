"""CLI entrypoint for Options GEX & Dealer Positioning Radar."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import analyze_dealer_positioning, build_sample_option_chain
from .report import render_gex_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gex-radar", description="Options Gamma Exposure (GEX) & Dealer Radar CLI.")
    parser.add_argument("--ticker", default="SPY")
    parser.add_argument("--spot", type=float, default=590.0)
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    chain = build_sample_option_chain(spot=args.spot)
    rep = analyze_dealer_positioning(args.ticker, args.spot, chain)
    print(f"=== {rep.ticker} Dealer GEX Radar (Spot=${rep.spot:,.2f}) ===")
    print(f"Regime     : {rep.regime}")
    print(f"Net GEX    : ${rep.total_net_gex / 1e6:+,.2f}M per 1% move | Net VEX: ${rep.total_net_vex / 1e6:+,.2f}M")
    print(f"Key Levels : Put Wall=${rep.put_wall:,.0f} | Gamma Flip={f'${rep.gamma_flip:,.2f}' if rep.gamma_flip else 'N/A'} | Call Wall=${rep.call_wall:,.0f}")
    if args.report:
        render_gex_html(rep, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
