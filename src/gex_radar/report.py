"""Warm editorial HTML report with SVG GEX Profile by Strike."""

from __future__ import annotations

from pathlib import Path

from .engine import GEXReport


def _gex_svg(rep: GEXReport, width: int = 760, height: int = 270) -> str:
    pad_l, pad_r, pad_t, pad_b = 58, 20, 24, 38
    pw, ph = width - pad_l - pad_r, height - pad_t - pad_b
    max_abs = max(max(abs(p.net_gex) for p in rep.profiles), 1.0)
    mid_y = pad_t + ph * 0.5
    step = pw / len(rep.profiles)
    bw = max(4.0, step * 0.62)

    bars = []
    for i, p in enumerate(rep.profiles):
        x = pad_l + i * step + (step - bw) * 0.5
        bh = (abs(p.net_gex) / max_abs) * (ph * 0.46)
        y = mid_y - bh if p.net_gex >= 0 else mid_y
        color = "#15803d" if p.net_gex >= 0 else "#c2410c"
        bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{color}" fill-opacity="0.82" />')
        if i % 2 == 0:
            bars.append(f'<text x="{x + bw * 0.5:.1f}" y="{height - 10}" fill="#78716c" font-size="10" text-anchor="middle">{p.strike:.0f}</text>')

    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="auto" '
        f'style="background:#fffaf3;border-radius:12px;border:1px solid rgba(180,83,9,0.16)">'
        f'<line x1="{pad_l}" y1="{mid_y:.1f}" x2="{width - pad_r}" y2="{mid_y:.1f}" stroke="#a89f96" stroke-dasharray="4 3" />'
        + "".join(bars)
        + f'<text x="{width - 175}" y="18" fill="#15803d" font-size="11" font-weight="600">■ Positive GEX</text>'
        + f'<text x="{width - 85}" y="18" fill="#c2410c" font-size="11" font-weight="600">■ Negative GEX</text>'
        + "</svg>"
    )


def render_gex_html(
    rep: GEXReport,
    output_path: str | Path | None = None,
    briefing: str | None = None,
    used_lm_studio: bool = False,
) -> str:
    flip_txt = f"${rep.gamma_flip:,.2f}" if rep.gamma_flip is not None else "N/A"
    brief_html = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_html = f'<section class="card"><h2>Dealer Flow Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;">{briefing}</pre></section>'
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Options GEX &amp; Dealer Radar — {rep.ticker}</title>
  <style>
    body {{ font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: linear-gradient(155deg, #fdfaf5 0%, #fff4e6 55%, #fae8d0 100%); color: #292524; margin: 0; padding: 32px; }}
    .wrap {{ max-width: 1040px; margin: 0 auto; }}
    h1 {{ color: #7c2d12; margin: 0 0 6px; }}
    .sub {{ color: #78716c; margin-bottom: 22px; }}
    .card {{ background: rgba(255, 254, 251, 0.92); border: 1px solid rgba(180, 83, 9, 0.16); border-radius: 16px; padding: 24px; margin-bottom: 18px; box-shadow: 0 10px 26px rgba(124, 45, 18, 0.06); }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 12px; }}
    .kpi {{ background: #fff7ed; border: 1px solid rgba(234, 88, 12, 0.16); border-radius: 12px; padding: 14px; }}
    .kpi span {{ display: block; font-size: 0.78rem; color: #78716c; }}
    .kpi strong {{ font-size: 1.2rem; color: #c2410c; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Options GEX &amp; Dealer Positioning Radar ({rep.ticker})</h1>
    <div class="sub">Spot: ${rep.spot:,.2f} · Regime: {rep.regime}</div>
    <section class="card">
      <div class="kpi-grid">
        <div class="kpi"><span>Total Net GEX (per 1%)</span><strong>${rep.total_net_gex / 1e6:+,.2f}M</strong></div>
        <div class="kpi"><span>Zero-Gamma Flip</span><strong>{flip_txt}</strong></div>
        <div class="kpi"><span>Call Wall (Resistance)</span><strong>${rep.call_wall:,.0f}</strong></div>
        <div class="kpi"><span>Put Wall (Support)</span><strong>${rep.put_wall:,.0f}</strong></div>
      </div>
    </section>
    <section class="card">
      <h2>Net Dealer Gamma Exposure Profile by Strike</h2>
      {_gex_svg(rep)}
    </section>
    {brief_html}
  </div>
</body>
</html>
"""
    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc, encoding="utf-8")
    return doc
