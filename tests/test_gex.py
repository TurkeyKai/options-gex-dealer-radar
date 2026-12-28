"""Unit tests for Options GEX & Dealer Positioning Radar."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gex_radar import analyze_dealer_positioning, build_sample_option_chain, render_gex_html


class TestGEXRadar(unittest.TestCase):
    def test_gex_walls_and_gamma_flip(self) -> None:
        chain = build_sample_option_chain(spot=590.0)
        rep = analyze_dealer_positioning("SPY", 590.0, chain)
        self.assertGreater(rep.call_wall, rep.put_wall)
        self.assertIsNotNone(rep.gamma_flip)
        self.assertGreater(rep.gamma_flip, rep.put_wall - 20)
        self.assertLess(rep.gamma_flip, rep.call_wall + 20)

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "gex.html"
            doc = render_gex_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)


if __name__ == "__main__":
    unittest.main()
