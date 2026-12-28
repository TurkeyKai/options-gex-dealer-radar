"""Unit tests for Options GEX & Dealer Positioning Radar."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gex_radar import (
    OptionContract,
    analyze_dealer_positioning,
    build_sample_option_chain,
    contract_gex_and_vex,
    load_chain_from_csv,
    render_gex_html,
)


class TestGEXRadar(unittest.TestCase):
    def test_call_put_gamma_magnitude_parity_and_sign_convention(self) -> None:
        call = OptionContract(strike=590.0, maturity_years=21 / 252.0, iv=0.18, open_interest=1000, side="call")
        put = OptionContract(strike=590.0, maturity_years=21 / 252.0, iv=0.18, open_interest=1000, side="put")
        cg, cv = contract_gex_and_vex(590.0, call)
        pg, pv = contract_gex_and_vex(590.0, put)
        self.assertGreater(cg, 0.0)
        self.assertAlmostEqual(cg, -pg, places=6)
        self.assertAlmostEqual(cv, -pv, places=6)

    def test_zero_or_invalid_inputs_return_zero_exposure(self) -> None:
        expired = OptionContract(strike=590.0, maturity_years=0.0, iv=0.18, open_interest=1000, side="call")
        zero_oi = OptionContract(strike=590.0, maturity_years=0.1, iv=0.18, open_interest=0, side="put")
        self.assertEqual(contract_gex_and_vex(590.0, expired), (0.0, 0.0))
        self.assertEqual(contract_gex_and_vex(590.0, zero_oi), (0.0, 0.0))
        self.assertEqual(contract_gex_and_vex(-10.0, zero_oi), (0.0, 0.0))

    def test_empty_chain_or_non_positive_spot_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            analyze_dealer_positioning("SPY", 590.0, [])
        chain = build_sample_option_chain(spot=590.0)
        with self.assertRaises(ValueError):
            analyze_dealer_positioning("SPY", 0.0, chain)

    def test_gex_walls_gamma_flip_and_zero_crossing_accuracy(self) -> None:
        chain = build_sample_option_chain(spot=590.0)
        rep = analyze_dealer_positioning("SPY", 590.0, chain)
        self.assertGreater(rep.call_wall, rep.put_wall)
        self.assertIsNotNone(rep.gamma_flip)
        assert rep.gamma_flip is not None
        self.assertGreater(rep.gamma_flip, rep.put_wall - 20)
        self.assertLess(rep.gamma_flip, rep.call_wall + 20)

        # Verify Net GEX is close to zero right at the Gamma Flip price
        net_at_flip = sum(contract_gex_and_vex(rep.gamma_flip, c)[0] for c in chain)
        self.assertLess(abs(net_at_flip), abs(rep.total_net_gex) * 0.05 + 1e5)

    def test_csv_option_chain_loader_supports_dte_and_maturity_years(self) -> None:
        csv_body = (
            "strike,dte,iv,open_interest,side,multiplier\n"
            "580,10,0.20,5000,put,100\n"
            "600,10,0.16,6000,call,100\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "chain.csv"
            csv_path.write_text(csv_body, encoding="utf-8")
            contracts = load_chain_from_csv(csv_path)
            self.assertEqual(len(contracts), 2)
            rep = analyze_dealer_positioning("SPY", 590.0, contracts)
            self.assertEqual(rep.call_wall, 600.0)
            self.assertEqual(rep.put_wall, 580.0)

    def test_warm_svg_html_report_generation(self) -> None:
        chain = build_sample_option_chain(spot=590.0)
        rep = analyze_dealer_positioning("SPY", 590.0, chain)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "gex.html"
            doc = render_gex_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("SPY", doc)


if __name__ == "__main__":
    unittest.main()
