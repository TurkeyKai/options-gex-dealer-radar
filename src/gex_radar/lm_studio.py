"""Zero-dependency local LM Studio client for Options GEX Dealer Radar."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .engine import GEXReport

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(rep: GEXReport) -> str:
    flip = f"${rep.gamma_flip:,.2f}" if rep.gamma_flip is not None else "N/A"
    return (
        "Offline Options GEX Desk Note (LM Studio not detected):\n"
        f"- {rep.ticker} (Spot=${rep.spot:,.2f}): Regime={rep.regime}, NetGEX=${rep.total_net_gex/1e6:+,.2f}M/1%.\n"
        f"- Key Levels: PutWall=${rep.put_wall:,.0f}, ZeroGammaFlip={flip}, CallWall=${rep.call_wall:,.0f}."
    )


def explain_gex_via_lm_studio(
    rep: GEXReport,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    flip = f"${rep.gamma_flip:,.2f}" if rep.gamma_flip is not None else "N/A"
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are an Index Options Dealer Flow Strategist. Summarize GEX regime, Zero-Gamma Flip, and Put/Call Walls in 3 crisp bullets."},
                {"role": "user", "content": f"Ticker={rep.ticker}, Spot=${rep.spot:,.2f}, Regime={rep.regime}, NetGEX=${rep.total_net_gex/1e6:+,.2f}M, Flip={flip}, PutWall=${rep.put_wall:,.0f}, CallWall=${rep.call_wall:,.0f}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(rep), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(rep), False)
