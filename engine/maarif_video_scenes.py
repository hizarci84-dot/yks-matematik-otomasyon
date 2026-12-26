"""Parametric Kozmik Cam Bento animated SVG scenes covering Maarif Posts #1-#84."""

import html as html_lib
import math
from typing import Callable, Dict, List, Optional, Tuple

THEME_C = {
    "cos": "#4ADE80",       # Electric Mint
    "sin": "#FB923C",       # Vivid Tangerine
    "sky": "#38BDF8",       # Sky Cyan (confirmed result)
    "indigo": "#A5B4FC",    # Soft Indigo accent
    "rose": "#FDBA74",      # Warm Peach/Coral highlight
    "red": "#FB7185",       # Alert Rose
    "ink": "#F8FAFC",       # Crisp Pure White
    "muted": "#94A3B8",     # Calm Slate
    "axis": "rgba(165, 180, 252, 0.28)",
    "grid": "rgba(165, 180, 252, 0.08)",
    "ghost_fill": "rgba(255, 255, 255, 0.05)",
    "ghost_stroke": "rgba(165, 180, 252, 0.34)",
    "glass_card": "rgba(255, 255, 255, 0.07)",
    "glass_bd": "rgba(255, 255, 255, 0.16)",
    "dot_bg": "#17173D",
}


def _esc(txt: str) -> str:
    return html_lib.escape(str(txt or ""), quote=True)


def _dot(x: float, y: float, col: str, r: float = 9.0, hollow: bool = False, extra: str = "") -> str:
    if hollow:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{THEME_C["dot_bg"]}" stroke="{col}" stroke-width="3.5" {extra}/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke="{THEME_C["dot_bg"]}" stroke-width="3" {extra}/>'


def _lbl(
    x: float,
    y: float,
    text: str,
    size: int = 24,
    col: str = "#F8FAFC",
    weight: int = 700,
    anchor: str = "middle",
    extra: str = "",
) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" fill="{col}" paint-order="stroke" stroke="rgba(15,23,42,0.78)" '
        f'stroke-width="6" stroke-linejoin="round" {extra}>{_esc(text)}</text>'
    )


def _wrap_svg(body: str, extra_defs: str = "") -> str:
    return f"""<svg id="diagram-layer" class="stage-svg" viewBox="0 0 1000 740" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="cGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="rgba(99, 102, 241, 0.04)"/>
      <stop offset="100%" stop-color="rgba(56, 189, 248, 0.14)"/>
    </radialGradient>
    <marker id="arrSky" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{THEME_C['sky']}"/>
    </marker>
    <marker id="arrSin" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{THEME_C['sin']}"/>
    </marker>
    <marker id="arrCos" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{THEME_C['cos']}"/>
    </marker>
    <marker id="arrAxis" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">
      <path d="M 0 2 L 10 5 L 0 8 z" fill="{THEME_C['muted']}"/>
    </marker>
    {extra_defs}
  </defs>
  {body}
</svg>"""


# ---------------------------------------------------------------------------
# 1. UNIT CIRCLE & TRIG MOTION
# ---------------------------------------------------------------------------

def _scene_post_15() -> Dict:
    """Bespoke rotating right-triangle proof from approved Kozmik Cam Bento v6."""
    c = THEME_C
    body = f"""
    <line x1="170" y1="385" x2="830" y2="385" stroke="{c['axis']}" stroke-width="2.5"/>
    <line x1="500" y1="690" x2="500" y2="75" stroke="{c['axis']}" stroke-width="2.5"/>
    <circle class="anim-draw" data-t0="0.15" data-t1="1.35" cx="500" cy="385" r="230"
            fill="url(#cGlow)" stroke="rgba(248,250,252,0.84)" stroke-width="3.2"/>
    {_lbl(752, 422, "cos", 22, c["muted"], 600, "start")}
    {_lbl(516, 102, "sin", 22, c["muted"], 600, "start")}

    <g class="anim-fade" data-t0="s2+0.3" data-t1="s2+1.0">
      <polygon points="500,385 699.2,385 699.2,270" fill="{c['ghost_fill']}"
               stroke="{c['ghost_stroke']}" stroke-width="2.2" stroke-dasharray="7 6"/>
    </g>

    <g class="anim-fade anim-rot" data-t0="1.0" data-t1="1.8"
       data-rot="500,385,0,-90,s2+0.35,s2+2.85">
      <polygon points="500,385 699.2,385 699.2,270" fill="rgba(74, 222, 128, 0.12)"/>
      <line x1="500" y1="385" x2="699.2" y2="385" stroke="{c['cos']}" stroke-width="8.5" stroke-linecap="round"/>
      <line x1="699.2" y1="385" x2="699.2" y2="270" stroke="{c['sin']}" stroke-width="8.5" stroke-linecap="round"/>
      <line x1="500" y1="385" x2="699.2" y2="270" stroke="{c['ink']}" stroke-width="4"/>
      {_dot(699.2, 270, c["ink"], 10)}
    </g>

    <g class="anim-fade" data-t0="1.4" data-t1="2.0" data-out0="s2-0.3" data-out1="s2+0.25">
      {_lbl(600, 432, "cos α", 28, c["cos"], 700, "middle")}
      {_lbl(600, 460, "(uzun kenar)", 20, c["muted"], 500, "middle")}
      {_lbl(738, 324, "sin α", 28, c["sin"], 700, "start")}
      {_lbl(738, 352, "(kısa)", 20, c["muted"], 500, "start")}
      {_lbl(568, 366, "α", 24, c["ink"], 700, "start")}
    </g>

    <g class="anim-fade" data-t0="s2+2.7" data-t1="s2+3.4">
      {_lbl(364, 194, "90° + α", 28, c["ink"], 700, "end")}
      {_lbl(442, 132, "−sin α", 26, c["sin"], 700, "middle")}
      {_lbl(524, 236, "cos α", 30, c["cos"], 700, "start")}
      {_lbl(524, 266, "artık dikey!", 21, c["sky"], 600, "start")}
    </g>
    """
    return {
        "svg": _wrap_svg(body),
        "pill_1": f'<span class="c-cos">Yatay = cos α</span> &nbsp;·&nbsp; <span class="c-sin">Dikey = sin α</span>',
        "pill_2": f'<span class="c-ok">sin(90° + α) = +cos α</span>',
    }


def _scene_unit_circle_anim(post_num: int) -> Dict:
    if post_num == 15:
        return _scene_post_15()

    c = THEME_C
    cx, cy, R = 500, 385, 225
    parts = [
        f'<line x1="{cx-R-70}" y1="{cy}" x2="{cx+R+85}" y2="{cy}" stroke="{c["axis"]}" stroke-width="2.5"/>',
        f'<line x1="{cx}" y1="{cy+R+70}" x2="{cx}" y2="{cy-R-75}" stroke="{c["axis"]}" stroke-width="2.5"/>',
        f'<circle class="anim-draw" data-t0="0.15" data-t1="1.35" cx="{cx}" cy="{cy}" r="{R}" fill="url(#cGlow)" stroke="rgba(248,250,252,0.84)" stroke-width="3.2"/>',
        _lbl(cx + R + 32, cy + 36, "cos (x)", 20, c["muted"], 600, "start"),
        _lbl(cx + 16, cy - R - 52, "sin (y)", 20, c["muted"], 600, "start"),
    ]

    if post_num == 3:
        # Angle wraps around −40° -> winds +360° counter-clockwise to 320° (positive coterminal!)
        rad40 = math.radians(-40)
        px, py = cx + R * math.cos(rad40), cy - R * math.sin(rad40)
        parts.append(f'<g class="anim-fade anim-rot" data-t0="1.0" data-t1="1.7" data-rot="{cx},{cy},0,-360,s2+0.4,s2+2.9">')
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{c["cos"]}" stroke-width="7" stroke-linecap="round"/>')
        parts.append(_dot(px, py, c["cos"], 10))
        parts.append('</g>')
        parts.append(_lbl(px + 24, py + 12, "−40°", 28, c["sin"], 700, "start", 'class="anim-fade" data-t0="1.4" data-t1="2.0" data-out0="s2-0.2" data-out1="s2+0.3"'))
        parts.append(_lbl(px + 26, py + 12, "+320° (Esas Ölçü)", 27, c["cos"], 700, "start", 'class="anim-fade" data-t0="s2+2.7" data-t1="s2+3.3"'))
        return {
            "svg": _wrap_svg("\n".join(parts)),
            "pill_1": '<span class="c-sin">Negatif açı: saat yönü</span>',
            "pill_2": '<span class="c-cos">−40° + 360° = +320°</span>',
        }

    if post_num == 7:
        # Ray sweeps from Quadrant I (37°) to Quadrant III (217°) showing sign flip
        rad1, rad2 = math.radians(37), math.radians(217)
        px1, py1 = cx + R * math.cos(rad1), cy - R * math.sin(rad1)
        px2, py2 = cx + R * math.cos(rad2), cy - R * math.sin(rad2)
        parts.append(f'<g class="anim-fade anim-rot" data-t0="1.0" data-t1="1.7" data-rot="{cx},{cy},0,-180,s2+0.4,s2+2.8">')
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{px1:.1f}" y2="{py1:.1f}" stroke="{c["cos"]}" stroke-width="6.5" stroke-linecap="round"/>')
        parts.append(_dot(px1, py1, c["cos"], 10))
        parts.append('</g>')
        parts.append('<g class="anim-fade" data-t0="1.4" data-t1="2.0" data-out0="s2" data-out1="s2+0.4">'
                     f'<line x1="{px1:.1f}" y1="{py1:.1f}" x2="{px1:.1f}" y2="{cy}" stroke="{c["sin"]}" stroke-width="4" stroke-dasharray="6 5"/>'
                     + _lbl(px1 + 22, py1 - 12, "I. Bölge (+, +)", 24, c["cos"], 700, "start") + '</g>')
        parts.append('<g class="anim-fade" data-t0="s2+2.6" data-t1="s2+3.3">'
                     f'<line x1="{px2:.1f}" y1="{py2:.1f}" x2="{px2:.1f}" y2="{cy}" stroke="{c["sin"]}" stroke-width="5" stroke-dasharray="6 5"/>'
                     f'<line x1="{cx}" y1="{cy}" x2="{px2:.1f}" y2="{cy}" stroke="{c["cos"]}" stroke-width="7"/>'
                     + _lbl(px2 - 22, py2 + 34, "III. Bölge (−, −)", 26, c["sin"], 700, "end") + '</g>')
        return {
            "svg": _wrap_svg("\n".join(parts)),
            "pill_1": '<span class="c-cos">Nokta = (cos x, sin x)</span>',
            "pill_2": '<span class="c-sin">III. Bölge: cos &lt; 0, sin &lt; 0</span>',
        }

    if post_num == 11:
        # tan x wall at x = cx + R; ray sweeps from 45° up toward 90°!
        wx = cx + R
        parts.append(f'<line x1="{wx}" y1="{cy+R+40}" x2="{wx}" y2="75" stroke="{c["indigo"]}" stroke-width="3" stroke-dasharray="8 6"/>')
        parts.append(_lbl(wx + 16, cy + R + 32, "x = 1 duvarı", 20, c["muted"], 600, "start"))
        # Ray 45 deg hits wall at (wx, cy - R) -> animates up to 88 deg
        rad45 = math.radians(45)
        px45, py45 = cx + R * math.cos(rad45), cy - R * math.sin(rad45)
        parts.append(f'<g class="anim-fade" data-t0="1.1" data-t1="1.8" data-out0="s2+0.2" data-out1="s2+0.6">'
                     f'<line x1="{cx}" y1="{cy}" x2="{wx}" y2="{cy - R}" stroke="{c["cos"]}" stroke-width="5"/>'
                     f'<line x1="{wx}" y1="{cy}" x2="{wx}" y2="{cy - R}" stroke="{c["sin"]}" stroke-width="8" stroke-linecap="round"/>'
                     + _dot(wx, cy - R, c["sin"], 10)
                     + _lbl(wx + 22, cy - R + 8, "tan 45° = 1", 25, c["sin"], 700, "start") + '</g>')
        parts.append(f'<g class="anim-fade anim-rot" data-t0="s2+0.4" data-t1="s2+1.0" data-rot="{cx},{cy},-45,-90,s2+0.6,s2+2.8">'
                     f'<line x1="{cx}" y1="{cy}" x2="{cx+310}" y2="{cy}" stroke="{c["sky"]}" stroke-width="6.5" marker-end="url(#arrSky)"/>'
                     '</g>')
        parts.append(_lbl(cx - 24, 128, "90° → Paralel, KESİŞME YOK (+∞)", 25, c["sin"], 700, "end",
                          'class="anim-fade" data-t0="s2+2.6" data-t1="s2+3.3"'))
        return {
            "svg": _wrap_svg("\n".join(parts)),
            "pill_1": '<span class="c-cos">45° duvarı kesti: Sonlu</span>',
            "pill_2": '<span class="c-sin">tan 90° = cos 90° = 0 → Tanımsız</span>',
        }

    if post_num == 23:
        # Four roots fanning symmetrically for cos(2x) = 1/2
        degs = [(30, c["cos"], "x₁"), (150, c["sky"], "x₂"), (210, c["sin"], "x₃"), (330, c["indigo"], "x₄")]
        for idx, (dg, col, lbl) in enumerate(degs):
            r = math.radians(dg)
            px, py = cx + R * math.cos(r), cy - R * math.sin(r)
            t0 = "1.1" if idx == 0 else f"s2+{0.4 + (idx - 1) * 0.7:.1f}"
            t1 = "1.7" if idx == 0 else f"s2+{1.0 + (idx - 1) * 0.7:.1f}"
            parts.append(f'<g class="anim-fade" data-t0="{t0}" data-t1="{t1}">')
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{col}" stroke-width="5.5" stroke-linecap="round"/>')
            parts.append(_dot(px, py, col, 10))
            lx, ly = cx + (R + 38) * math.cos(r), cy - (R + 34) * math.sin(r)
            parts.append(_lbl(lx, ly + 8, lbl, 26, col, 700, "middle"))
            parts.append('</g>')
        return {
            "svg": _wrap_svg("\n".join(parts)),
            "pill_1": '<span class="c-cos">cos u = ½ → 2 temel açı</span>',
            "pill_2": '<span class="c-sin">Açı 2x ise [0, 2π) içinde 4 KÖK!</span>',
        }

    # #54: sin^2 x + cos^2 x = 1 Pythagorean triangle inside unit circle
    rad = math.radians(38)
    px, py = cx + R * math.cos(rad), cy - R * math.sin(rad)
    parts.append(f'<polygon class="anim-fade" data-t0="1.0" data-t1="1.7" points="{cx},{cy} {px:.1f},{cy} {px:.1f},{py:.1f}" fill="rgba(74,222,128,0.14)"/>')
    parts.append(f'<line class="anim-draw" data-t0="1.2" data-t1="2.0" x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{cy}" stroke="{c["cos"]}" stroke-width="8" stroke-linecap="round"/>')
    parts.append(f'<line class="anim-draw" data-t0="1.7" data-t1="2.5" x1="{px:.1f}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{c["sin"]}" stroke-width="8" stroke-linecap="round"/>')
    parts.append(f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.2" x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{c["sky"]}" stroke-width="6.5" stroke-linecap="round"/>')
    parts.append(_dot(px, py, c["ink"], 10, extra='class="anim-fade" data-t0="1.6" data-t1="2.2"'))
    parts.append(_lbl((cx + px) / 2, cy + 36, "cos x", 25, c["cos"], 700, "middle", 'class="anim-fade" data-t0="1.5" data-t1="2.1"'))
    parts.append(_lbl(px + 22, (cy + py) / 2 + 6, "sin x", 25, c["sin"], 700, "start", 'class="anim-fade" data-t0="1.9" data-t1="2.5"'))
    parts.append(_lbl((cx + px) / 2 - 22, (cy + py) / 2 - 20, "r = 1", 26, c["sky"], 700, "end", 'class="anim-fade" data-t0="s2+0.9" data-t1="s2+1.5"'))
    return {
        "svg": _wrap_svg("\n".join(parts)),
        "pill_1": '<span class="c-cos">Birim çember yarıçapı = 1</span>',
        "pill_2": '<span class="c-ok">cos²x + sin²x = 1² = 1</span>',
    }


# ---------------------------------------------------------------------------
# 2. CURVE / FUNCTION / CALCULUS / ANALYTIC GEOMETRY ANIMATIONS
# ---------------------------------------------------------------------------

def _sample_poly(fn: Callable[[float], Optional[float]], x0: float, x1: float, y0: float, y1: float,
                 mx: Callable[[float], float], my: Callable[[float], float], steps: int = 160) -> List[str]:
    segs: List[List[Tuple[float, float]]] = []
    cur: List[Tuple[float, float]] = []
    for i in range(steps + 1):
        xv = x0 + (x1 - x0) * (i / steps)
        try:
            yv = fn(xv)
        except Exception:
            yv = None
        if yv is not None and math.isfinite(yv) and (y0 - 0.15) <= yv <= (y1 + 0.15):
            sx, sy = mx(xv), my(yv)
            if cur and abs(sy - cur[-1][1]) > 140:
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
            cur.append((sx, sy))
        else:
            if len(cur) > 1:
                segs.append(cur)
            cur = []
    if len(cur) > 1:
        segs.append(cur)
    return [" ".join(f"{x:.1f},{y:.1f}" for x, y in s) for s in segs]


def _make_curve_plot(
    x_range: Tuple[float, float],
    y_range: Tuple[float, float],
    curves_spec: List[Dict],
    dots: Optional[List[Dict]] = None,
    lines: Optional[List[Dict]] = None,
    labels: Optional[List[Dict]] = None,
    v_asym: Optional[List[Tuple[float, str]]] = None,
    h_asym: Optional[List[Tuple[float, str]]] = None,
    extra_svg: str = "",
) -> str:
    c = THEME_C
    px0, px1, py0, py1 = 120, 880, 95, 645
    x0, x1 = x_range
    y0, y1 = y_range

    def mx(x: float) -> float:
        return px0 + (x - x0) / (x1 - x0) * (px1 - px0)

    def my(y: float) -> float:
        return py1 - (y - y0) / (y1 - y0) * (py1 - py0)

    parts = []
    for gx in range(int(math.ceil(x0)), int(math.floor(x1)) + 1):
        parts.append(f'<line x1="{mx(gx):.1f}" y1="{py0}" x2="{mx(gx):.1f}" y2="{py1}" stroke="{c["grid"]}" stroke-width="1"/>')
    for gy in range(int(math.ceil(y0)), int(math.floor(y1)) + 1):
        parts.append(f'<line x1="{px0}" y1="{my(gy):.1f}" x2="{px1}" y2="{my(gy):.1f}" stroke="{c["grid"]}" stroke-width="1"/>')

    if y0 <= 0 <= y1:
        parts.append(f'<line x1="{px0-20}" y1="{my(0):.1f}" x2="{px1+25}" y2="{my(0):.1f}" stroke="{c["axis"]}" stroke-width="2.4" marker-end="url(#arrAxis)"/>')
        parts.append(_lbl(px1 + 22, my(0) - 14, "x", 20, c["muted"], 600, "end"))
    if x0 <= 0 <= x1:
        parts.append(f'<line x1="{mx(0):.1f}" y1="{py1+20}" x2="{mx(0):.1f}" y2="{py0-22}" stroke="{c["axis"]}" stroke-width="2.4" marker-end="url(#arrAxis)"/>')
        parts.append(_lbl(mx(0) + 16, py0 - 4, "y", 20, c["muted"], 600, "start"))

    for ax_v, albl in (v_asym or []):
        sx = mx(ax_v)
        parts.append(f'<line class="anim-fade" data-t0="0.8" data-t1="1.4" x1="{sx:.1f}" y1="{py0}" x2="{sx:.1f}" y2="{py1}" stroke="{c["sin"]}" stroke-width="3" stroke-dasharray="8 6"/>')
        if albl:
            parts.append(_lbl(sx, py1 + 34, albl, 22, c["sin"], 700, "middle", 'class="anim-fade" data-t0="0.9" data-t1="1.5"'))

    for ay_v, albl in (h_asym or []):
        sy = my(ay_v)
        parts.append(f'<line class="anim-fade" data-t0="s2+0.2" data-t1="s2+0.8" x1="{px0}" y1="{sy:.1f}" x2="{px1}" y2="{sy:.1f}" stroke="{c["sin"]}" stroke-width="3" stroke-dasharray="8 6"/>')
        if albl:
            parts.append(_lbl(px0 + 14, sy - 14, albl, 22, c["sin"], 700, "start", 'class="anim-fade" data-t0="s2+0.3" data-t1="s2+0.9"'))

    for idx, cs in enumerate(curves_spec):
        ca, cb = cs.get("domain", (x0, x1))
        segs = _sample_poly(cs["fn"], ca, cb, y0, y1, mx, my)
        col = cs.get("col", c["cos"])
        sw = cs.get("width", 6.5)
        t0 = cs.get("t0", "0.35" if idx == 0 else "s2+0.4")
        t1 = cs.get("t1", "1.95" if idx == 0 else "s2+2.1")
        move_attr = f' data-move="{cs["move"]}"' if cs.get("move") else ""
        fade_cls = " anim-fade" if cs.get("fade_out") else ""
        fade_attr = f' data-t0="{t0}" data-t1="{t1}" data-out0="{cs["fade_out"][0]}" data-out1="{cs["fade_out"][1]}"' if cs.get("fade_out") else ""
        wrap_open = f'<g class="anim-move{fade_cls}"{move_attr}{fade_attr}>' if (move_attr or fade_attr) else ""
        wrap_close = "</g>" if wrap_open else ""
        if wrap_open:
            parts.append(wrap_open)
        for seg_pts in segs:
            if cs.get("dashed"):
                parts.append(f'<polyline class="anim-fade" data-t0="{t0}" data-t1="{t1}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-dasharray="9 7" points="{seg_pts}"/>')
            else:
                parts.append(f'<polyline class="anim-draw" data-t0="{t0}" data-t1="{t1}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" points="{seg_pts}"/>')
        if wrap_close:
            parts.append(wrap_close)

    for ln in (lines or []):
        sx0, sy0 = mx(ln["p0"][0]), my(ln["p0"][1])
        sx1, sy1 = mx(ln["p1"][0]), my(ln["p1"][1])
        mk = f' marker-end="url(#{ln["marker"]})"' if ln.get("marker") else ""
        dash = ' stroke-dasharray="8 6"' if ln.get("dashed") else ""
        extra = f'class="anim-fade" data-t0="{ln.get("t0","1.0")}" data-t1="{ln.get("t1","1.8")}"'
        if ln.get("out"):
            extra += f' data-out0="{ln["out"][0]}" data-out1="{ln["out"][1]}"'
        parts.append(f'<line {extra} x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" stroke="{ln.get("col", c["sin"])}" stroke-width="{ln.get("w", 4.5)}"{dash}{mk}/>')

    for pt in (dots or []):
        sx, sy = mx(pt["x"]), my(pt["y"])
        extra = f'class="anim-fade" data-t0="{pt.get("t0","1.4")}" data-t1="{pt.get("t1","2.0")}"'
        if pt.get("out"):
            extra += f' data-out0="{pt["out"][0]}" data-out1="{pt["out"][1]}"'
        parts.append(_dot(sx, sy, pt.get("col", c["sin"]), pt.get("r", 10), pt.get("hollow", False), extra))
        if pt.get("label"):
            parts.append(_lbl(
                sx + pt.get("dx", 16), sy + pt.get("dy", -14), pt["label"],
                pt.get("size", 23), pt.get("col", c["sin"]), 700, pt.get("anchor", "start"), extra
            ))

    for lb in (labels or []):
        extra = f'class="anim-fade" data-t0="{lb.get("t0","1.4")}" data-t1="{lb.get("t1","2.1")}"'
        if lb.get("out"):
            extra += f' data-out0="{lb["out"][0]}" data-out1="{lb["out"][1]}"'
        parts.append(_lbl(mx(lb["x"]), my(lb["y"]), lb["text"], lb.get("size", 24), lb.get("col", c["cos"]), 700, lb.get("anchor", "middle"), extra))

    if extra_svg:
        parts.append(extra_svg)

    return _wrap_svg("\n".join(parts))


def _scene_curve_anim(post_num: int) -> Dict:
    c = THEME_C
    # Parabol & Quadratic & Transformations (#18, #21, #22, #29)
    if post_num == 18:
        # Vertex shift animation: x^2 shifts +3 right and +2 up into (x-3)^2 + 2
        px0, px1, py0, py1 = 120, 880, 95, 645
        dx_px = 3.0 / 9.0 * (px1 - px0)
        dy_px = -2.0 / 10.5 * (py1 - py0)
        svg = _make_curve_plot(
            (-2.8, 6.2), (-0.8, 9.7),
            curves_spec=[
                {"fn": lambda x: x * x, "col": c["muted"], "dashed": True, "t0": "0.4", "t1": "1.6"},
                {"fn": lambda x: x * x, "col": c["cos"], "t0": "0.6", "t1": "2.0", "move": f"0,0,{dx_px:.1f},{dy_px:.1f},s2+0.4,s2+2.6"},
            ],
            dots=[
                {"x": 0, "y": 0, "col": c["muted"], "label": "Tepe (0, 0)", "dx": -14, "anchor": "end", "t0": "1.4", "t1": "2.0"},
                {"x": 3, "y": 2, "col": c["sin"], "label": "T(3, 2)", "dx": 16, "dy": 8, "t0": "s2+2.4", "t1": "s2+3.0"},
            ],
            lines=[
                {"p0": (0, 0), "p1": (3, 0), "col": c["sin"], "marker": "arrSin", "t0": "s2+0.5", "t1": "s2+1.3"},
                {"p0": (3, 0), "p1": (3, 2), "col": c["sky"], "marker": "arrSky", "t0": "s2+1.4", "t1": "s2+2.3"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Referans: y = x²</span>', "pill_2": '<span class="c-sin">+3 sağa, +2 yukarı → (x−3)² + 2</span>'}

    if post_num == 22:
        # Discriminant Delta drops parabola vertically from above x-axis -> tangent (Delta=0) -> 2 roots (Delta>0)
        svg = _make_curve_plot(
            (-0.6, 4.6), (-2.4, 5.8),
            curves_spec=[
                {"fn": lambda x: (x - 2) ** 2 + 1.4, "col": c["sky"], "dashed": True, "t0": "0.4", "t1": "1.6"},
                {"fn": lambda x: (x - 2) ** 2, "col": c["sin"], "t0": "s2+0.2", "t1": "s2+1.8", "width": 7.5},
                {"fn": lambda x: (x - 2) ** 2 - 1.6, "col": c["cos"], "t0": "s2+1.4", "t1": "s2+2.8"},
            ],
            dots=[
                {"x": 2, "y": 0, "col": c["sin"], "label": "Δ = 0 (Teğet!)", "dy": 34, "anchor": "middle", "t0": "s2+1.2", "t1": "s2+1.8"},
                {"x": 2 - math.sqrt(1.6), "y": 0, "col": c["cos"], "t0": "s2+2.4", "t1": "s2+2.9"},
                {"x": 2 + math.sqrt(1.6), "y": 0, "col": c["cos"], "t0": "s2+2.4", "t1": "s2+2.9"},
            ],
            labels=[
                {"x": 2, "y": 4.6, "text": "Δ < 0 (Kök Yok)", "col": c["sky"], "t0": "1.2", "t1": "1.9"},
                {"x": 3.55, "y": -1.3, "text": "Δ > 0 (2 Kök)", "col": c["cos"], "t0": "s2+2.5", "t1": "s2+3.1"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-ok">Δ = b² − 4ac</span>', "pill_2": '<span class="c-sin">Δ = 0 ise parabol x-eksenine TEĞET</span>'}

    if post_num == 29:
        # |f(x)| reflection upward + negative flip
        svg = _make_curve_plot(
            (-1.2, 7.2), (-2.5, 9.2),
            curves_spec=[
                {"fn": lambda x: 2 * x - 6, "col": c["muted"], "dashed": True, "t0": "0.3", "t1": "1.5"},
                {"fn": lambda x: abs(2 * x - 6), "col": c["cos"], "t0": "0.8", "t1": "2.4"},
                {"fn": lambda x: -abs(2 * x - 6) + 8, "col": c["sin"], "t0": "s2+0.5", "t1": "s2+2.3"},
            ],
            dots=[
                {"x": 3, "y": 0, "col": c["cos"], "label": "Köşe (3, 0)", "dy": 32, "anchor": "middle", "t0": "1.6", "t1": "2.2"},
                {"x": 3, "y": 8, "col": c["sin"], "label": "Tepe (3, 8)", "dy": -18, "anchor": "middle", "t0": "s2+1.8", "t1": "s2+2.5"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Eksi kısım yukarı katlanır</span>', "pill_2": '<span class="c-sin">Başında (−) varsa V aşağı döner</span>'}

    if post_num == 21 or post_num == 25:
        if post_num == 21:
            svg = _make_curve_plot(
                (-2.5, 4.5), (-2.2, 6.2),
                curves_spec=[
                    {"fn": lambda x: x, "col": c["muted"], "dashed": True, "t0": "0.3", "t1": "1.5"},
                    {"fn": lambda x: -2 * x + 3, "col": c["cos"], "t0": "s2+0.3", "t1": "s2+2.0"},
                ],
                dots=[
                    {"x": 0, "y": 3, "col": c["sin"], "label": "(0, 3)", "t0": "s2+1.8", "t1": "s2+2.4"},
                    {"x": 1.5, "y": 0, "col": c["sin"], "label": "(1.5, 0)", "dy": 30, "t0": "s2+2.1", "t1": "s2+2.7"},
                ],
            )
            return {"svg": svg, "pill_1": '<span class="c-cos">Referans: y = x doğrusu</span>', "pill_2": '<span class="c-sin">x=0 → y=3  ·  y=0 → x=1.5</span>'}
        svg = _make_curve_plot(
            (-3.2, 4.2), (-3.2, 5.2),
            curves_spec=[
                {"fn": lambda x: 0.9 * x + 1, "col": c["cos"], "t0": "0.4", "t1": "1.8"},
                {"fn": lambda x: -1.1 * x + 2, "col": c["sin"], "t0": "s2+0.4", "t1": "s2+1.9"},
            ],
            labels=[
                {"x": 2.4, "y": 4.0, "text": "m > 0 (Artan)", "col": c["cos"], "t0": "1.2", "t1": "1.9"},
                {"x": 2.5, "y": -1.6, "text": "m < 0 (Azalan)", "col": c["sin"], "t0": "s2+1.4", "t1": "s2+2.1"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">m &gt; 0 ise grafik tırmanır</span>', "pill_2": '<span class="c-sin">Azalan doğru için katsayı &lt; 0</span>'}

    if post_num in (14, 34):
        if post_num == 14:
            svg = _make_curve_plot(
                (-3.5, 3.5), (-4.2, 5.2),
                curves_spec=[
                    {"fn": lambda x: 0.4 * x * x, "col": c["cos"], "t0": "0.4", "t1": "1.9"},
                    {"fn": lambda x: 0.16 * x ** 3, "col": c["sin"], "t0": "s2+0.4", "t1": "s2+2.1"},
                ],
                labels=[
                    {"x": -2.1, "y": 3.2, "text": "Çift: y-ekseni simetrisi", "col": c["cos"], "t0": "1.5", "t1": "2.1"},
                    {"x": 2.1, "y": -2.5, "text": "Tek: Orijin simetrisi", "col": c["sin"], "t0": "s2+1.6", "t1": "s2+2.3"},
                ],
            )
            return {"svg": svg, "pill_1": '<span class="c-cos">f(−x) = f(x) → ÇİFT fonksiyon</span>', "pill_2": '<span class="c-sin">f(−x) = −f(x) → TEK fonksiyon</span>'}
        svg = _make_curve_plot(
            (-1.5, 5.5), (-1.5, 5.5),
            curves_spec=[
                {"fn": lambda x: x, "col": c["muted"], "dashed": True, "t0": "0.2", "t1": "1.2"},
                {"fn": lambda x: 0.5 * x + 1.5, "col": c["cos"], "t0": "0.6", "t1": "2.0"},
                {"fn": lambda x: 2 * (x - 1.5), "col": c["sin"], "t0": "s2+0.5", "t1": "s2+2.1"},
            ],
            dots=[
                {"x": 0, "y": 1.5, "col": c["cos"], "label": "(0, 1.5)", "dx": -14, "anchor": "end", "t0": "1.5", "t1": "2.1"},
                {"x": 1.5, "y": 0, "col": c["sin"], "label": "(1.5, 0)", "dy": 32, "t0": "s2+1.6", "t1": "s2+2.2"},
            ],
            labels=[{"x": 4.3, "y": 4.6, "text": "y = x aynası", "col": c["muted"], "t0": "0.9", "t1": "1.5"}],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Simetri ekseni: y = x doğrusu</span>', "pill_2": '<span class="c-sin">(a, b) noktası (b, a) olur</span>'}

    if post_num == 16:
        svg = _make_curve_plot(
            (-3.0, 3.5), (-3.5, 4.0),
            curves_spec=[{"fn": lambda x: 0.35 * (x + 2) * (x - 0.5) * (x - 2.5), "col": c["cos"], "t0": "0.4", "t1": "2.3"}],
            dots=[
                {"x": -2, "y": 0, "col": c["sin"], "label": "Kök −2", "dy": -16, "t0": "s2+0.3", "t1": "s2+0.9"},
                {"x": 0.5, "y": 0, "col": c["sin"], "label": "0.5", "dy": 30, "t0": "s2+0.9", "t1": "s2+1.5"},
                {"x": 2.5, "y": 0, "col": c["sin"], "label": "2.5", "dy": -16, "t0": "s2+1.5", "t1": "s2+2.1"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Polinom tüm ℝ üzerinde pürüzsüzdür</span>', "pill_2": '<span class="c-sin">Üsler daima Doğal Sayı (ℕ) olmalı</span>'}

    if post_num == 19:
        # Trigonometric period halving: cos(x) vs cos^2(2x)
        svg = _make_curve_plot(
            (0, 2 * math.pi), (-1.4, 1.5),
            curves_spec=[
                {"fn": lambda x: math.cos(x), "col": c["muted"], "dashed": True, "t0": "0.4", "t1": "1.8"},
                {"fn": lambda x: math.cos(2 * x) ** 2, "col": c["cos"], "t0": "s2+0.4", "t1": "s2+2.4"},
            ],
            v_asym=[(math.pi / 2, "T = π/2")],
            labels=[{"x": math.pi * 1.1, "y": 1.25, "text": "Kare olunca negatif kısım yukarı katlanır!", "col": c["sin"], "t0": "s2+1.5", "t1": "s2+2.2"}],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">cos x periyodu: 2π</span>', "pill_2": '<span class="c-ok">Kuvvet çift → T = π / |k|</span>'}

    if post_num in (26, 27, 30, 31, 39):
        if post_num == 26:
            svg = _make_curve_plot(
                (-1, 6), (-0.8, 3.2),
                curves_spec=[{"fn": lambda x: math.sqrt(max(0, x)), "domain": (0, 6), "col": c["cos"], "t0": "0.5", "t1": "2.1"}],
                dots=[{"x": 0, "y": 0, "col": c["sin"], "label": "Başlangıç (İçi ≥ 0)", "dy": -18, "t0": "1.6", "t1": "2.3"}],
            )
            return {"svg": svg, "pill_1": '<span class="c-cos">Karekök reelde tek yöne uzar</span>', "pill_2": '<span class="c-sin">İçerisi ≥ 0 olmak zorunda!</span>'}
        if post_num == 30:
            svg = _make_curve_plot(
                (-2, 6), (0, 10),
                curves_spec=[{"fn": lambda x: 3 / (x - 2) + 5 if abs(x - 2) > 0.2 else None, "col": c["cos"], "t0": "0.5", "t1": "2.2"}],
                v_asym=[(2.0, "x = 2 yasak")],
                h_asym=[(5.0, "y = 5 ulaşılmaz")],
            )
            return {"svg": svg, "pill_1": '<span class="c-cos">Payda 0 olamaz: x ≠ 2</span>', "pill_2": '<span class="c-sin">Yatay &amp; Düşey Asimptot oluşur</span>'}
        svg = _make_curve_plot(
            (-2.5, 5.5), (-2.5, 5.5),
            curves_spec=[
                {"fn": lambda x: x, "col": c["muted"], "dashed": True, "t0": "0.2", "t1": "1.2"},
                {"fn": lambda x: 2 ** x, "domain": (-2.5, 2.45), "col": c["cos"], "t0": "0.6", "t1": "2.0"},
                {"fn": lambda x: math.log2(x) if x > 0.05 else None, "domain": (0.14, 5.5), "col": c["sin"], "t0": "s2+0.5", "t1": "s2+2.2"},
            ],
            dots=[
                {"x": 0, "y": 1, "col": c["cos"], "label": "(0, 1)", "dx": -14, "anchor": "end", "t0": "1.4", "t1": "2.1"},
                {"x": 1, "y": 0, "col": c["sin"], "label": "(1, 0)", "dy": 32, "t0": "s2+1.6", "t1": "s2+2.2"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Üstel: aˣ hızla büyür</span>', "pill_2": '<span class="c-sin">y = x simetrisi: logₐ(x)</span>'}

    # Limits, Continuity, Derivative Tangents, Optimization (#28, #32, #36, #40, #44, #48, #52, #56, #60, #64)
    if post_num in (28, 36, 40):
        svg = _make_curve_plot(
            (-1, 5), (0, 6),
            curves_spec=[
                {"fn": lambda x: 0.6 * x + 1, "domain": (-1, 1.98), "col": c["cos"], "t0": "0.4", "t1": "1.8"},
                {"fn": lambda x: 0.6 * x + 2.4, "domain": (2.02, 5), "col": c["sin"], "t0": "s2+0.3", "t1": "s2+1.7"},
            ],
            v_asym=[(2.0, "x = 2")],
            dots=[
                {"x": 2, "y": 2.2, "col": c["cos"], "hollow": True, "label": "Soldan → 2.2", "dx": -16, "anchor": "end", "t0": "1.5", "t1": "2.1"},
                {"x": 2, "y": 3.6, "col": c["sin"], "hollow": False, "label": "Sağdan → 3.6", "dx": 16, "t0": "s2+1.4", "t1": "s2+2.0"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Soldan yaklaşım ≠ Sağdan</span>', "pill_2": '<span class="c-sin">Sağ = Sol = f(a) ise SÜREKLİ!</span>'}

    if post_num == 32:
        svg = _make_curve_plot(
            (0, 8), (0, 4.2),
            curves_spec=[{"fn": lambda x: 3 - 4 / (x + 1), "domain": (0, 8), "col": c["cos"], "t0": "0.5", "t1": "2.2"}],
            h_asym=[(3.0, "x → ∞ iken y = 3 asimptotu")],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">x büyüdükçe eğri çizgiye yapışır</span>', "pill_2": '<span class="c-ok">Dereceler eşit → Başkatsayı oranı!</span>'}

    if post_num in (44, 52, 56):
        # Secant line rotates / slides onto exact tangent at (3, 2.5)!
        svg = _make_curve_plot(
            (-0.5, 5.5), (0, 7.5),
            curves_spec=[
                {"fn": lambda x: 0.4 * x * x - 1.2 * x + 2.5, "col": c["cos"], "t0": "0.4", "t1": "1.9"},
                {"fn": lambda x: 1.2 * (x - 3) + 2.5, "domain": (1, 5), "col": c["sin"], "t0": "s2+0.5", "t1": "s2+2.1"},
            ],
            lines=[{"p0": (1, 4.1), "p1": (4.5, 5.2), "col": c["muted"], "dashed": True, "t0": "1.2", "t1": "1.9", "out": ("s2+0.4", "s2+1.2")}],
            dots=[{"x": 3, "y": 2.5, "col": c["sin"], "label": "Teğet Eğimi = f'(x₀)", "dx": 16, "t0": "s2+1.6", "t1": "s2+2.2"}],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Kiriş iki noktayı keser</span>', "pill_2": '<span class="c-sin">Δx → 0 iken kiriş TEĞETE döner!</span>'}

    if post_num == 48:
        svg = _make_curve_plot(
            (-3.4, 3.4), (-0.4, 6.2),
            curves_spec=[{"fn": lambda x: abs(x * x - 4), "col": c["sin"], "t0": "0.4", "t1": "2.2"}],
            dots=[
                {"x": -2, "y": 0, "col": c["sin"], "label": "Sivri Uç (Türevsiz)", "dx": -12, "dy": -22, "anchor": "end", "t0": "s2+0.4", "t1": "s2+1.2"},
                {"x": 2, "y": 0, "col": c["sin"], "label": "Sivri Uç", "dx": 12, "dy": -22, "t0": "s2+1.0", "t1": "s2+1.8"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-sin">Ani kırılmada tek teğet çizilmez</span>', "pill_2": '<span class="c-ok">Sürekli olsa bile türev YOK!</span>'}

    if post_num in (60, 64):
        svg = _make_curve_plot(
            (-3.5, 3.5), (-3.5, 11.5),
            curves_spec=[{"fn": lambda x: 0.35 * (x ** 3 - 12 * x) + 4, "col": c["cos"], "t0": "0.4", "t1": "2.2"}],
            dots=[
                {"x": -2, "y": 9.6, "col": c["cos"], "label": "Yerel Maks (f'=0)", "dx": 14, "dy": -12, "t0": "s2+0.4", "t1": "s2+1.1"},
                {"x": 2, "y": -1.6, "col": c["sin"], "label": "Yerel Min (f'=0)", "dx": -14, "dy": -16, "anchor": "end", "t0": "s2+1.2", "t1": "s2+1.9"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Zirve &amp; dip noktalarda eğim 0</span>', "pill_2": '<span class="c-sin">İşaret (+ → −) Maks · (− → +) Min</span>'}

    # Analytic line slope & distance (#66, #70)
    if post_num == 66:
        svg = _make_curve_plot(
            (-0.5, 8.5), (-5.5, 5.5),
            curves_spec=[{"fn": lambda x: 4 / 3 * (x - 1) - 4, "domain": (1, 7), "col": c["sky"], "t0": "s2+1.2", "t1": "s2+2.4"}],
            lines=[
                {"p0": (1, -4), "p1": (7, -4), "col": c["cos"], "marker": "arrCos", "t0": "0.6", "t1": "1.4"},
                {"p0": (7, -4), "p1": (7, 4), "col": c["sin"], "marker": "arrSin", "t0": "1.3", "t1": "2.1"},
            ],
            dots=[
                {"x": 1, "y": -4, "col": c["cos"], "label": "A(1, −4)", "dy": 30, "anchor": "middle", "t0": "0.5", "t1": "1.1"},
                {"x": 7, "y": 4, "col": c["sin"], "label": "B(7, 4)", "dy": -16, "t0": "1.9", "t1": "2.5"},
            ],
            labels=[
                {"x": 4, "y": -5.0, "text": "Δx = 6", "col": c["cos"], "t0": "1.2", "t1": "1.8"},
                {"x": 7.6, "y": 0, "text": "Δy = 8", "col": c["sin"], "t0": "1.8", "t1": "2.4"},
            ],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Yatay 6 · Dikey 8</span>', "pill_2": '<span class="c-ok">Hipotenüs = √(6² + 8²) = 10</span>'}

    # #70 Perpendicular lines m1 * m2 = -1
    svg = _make_curve_plot(
        (-4, 4), (-4, 5),
        curves_spec=[
            {"fn": lambda x: 2 / 3 * x + 1, "col": c["cos"], "t0": "0.4", "t1": "1.7"},
            {"fn": lambda x: -3 / 2 * x + 1, "col": c["sin"], "t0": "s2+0.4", "t1": "s2+1.8"},
        ],
        dots=[{"x": 0, "y": 1, "col": c["sky"], "label": "90° Dik Kesişim", "t0": "s2+1.5", "t1": "s2+2.2"}],
    )
    return {"svg": svg, "pill_1": '<span class="c-cos">Doğru 1 eğimi: m₁ = 2/3</span>', "pill_2": '<span class="c-sin">Dik doğru eğimi: m₁·m₂ = −1 → −3/2</span>'}


# ---------------------------------------------------------------------------
# 3. INTERVALS / INEQUALITIES / SIGN TABLES (#9, #24, #33, #35, #38, #43, #47)
# ---------------------------------------------------------------------------

def _scene_interval_anim(post_num: int) -> Dict:
    c = THEME_C
    x0, x1 = 135, 865

    def _track(y: float, vmin: float, vmax: float, a: float, b: float, ca: bool, cb: bool,
               col: str, lbl: str, t0: str, t1: str) -> str:
        mx = lambda v: x0 + 40 + (v - vmin) / (vmax - vmin) * (x1 - x0 - 80)
        sa, sb = mx(a), mx(b)
        parts = [
            _lbl(x0, y - 48, lbl, 25, col, 700, "start", f'class="anim-fade" data-t0="{t0}" data-t1="{t1}"'),
            f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{c["axis"]}" stroke-width="3" marker-end="url(#arrAxis)"/>',
            f'<line class="anim-draw" data-t0="{t0}" data-t1="{t1}" x1="{sa:.1f}" y1="{y}" x2="{sb:.1f}" y2="{y}" stroke="{col}" stroke-width="10" stroke-linecap="round"/>',
            _dot(sa, y, col, 11, hollow=not ca, extra=f'class="anim-fade" data-t0="{t0}" data-t1="{t1}"'),
            _dot(sb, y, col, 11, hollow=not cb, extra=f'class="anim-fade" data-t0="{t0}" data-t1="{t1}"'),
            _lbl(sa, y + 42, f"{a:g}", 23, c["ink"], 700, "middle", f'class="anim-fade" data-t0="{t0}" data-t1="{t1}"'),
            _lbl(sb, y + 42, f"{b:g}", 23, c["ink"], 700, "middle", f'class="anim-fade" data-t0="{t0}" data-t1="{t1}"'),
        ]
        return "\n".join(parts)

    if post_num == 9:
        body = "\n".join([
            _track(185, -4, 9, -3, 4, False, True, c["cos"], "A = (−3, 4]", "0.4", "1.6"),
            _track(365, -4, 9, 1, 8, True, False, c["sin"], "B = [1, 8)", "1.3", "2.4"),
            _track(555, -4, 9, 1, 4, True, True, c["sky"], "Kesişim A ∩ B = [1, 4]", "s2+0.5", "s2+2.2"),
        ])
        return {"svg": _wrap_svg(body), "pill_1": '<span class="c-cos">Açık parantez ( ○ hariç · [ ● dahil</span>', "pill_2": '<span class="c-ok">Ortak boyalı bölge = [1, 4]</span>'}

    if post_num in (24, 38):
        # Sign table with glowing denominator hole
        y = 355
        parts = [
            _lbl(500, 155, "İşaret Tablosu & Payda Kökü Tuzağı", 28, c["ink"], 700, "middle", 'class="anim-fade" data-t0="0.3" data-t1="1.0"'),
            f'<line x1="135" y1="{y}" x2="865" y2="{y}" stroke="{c["axis"]}" stroke-width="3.2" marker-end="url(#arrAxis)"/>',
        ]
        roots = [(265, "−2 ●", c["cos"], False, "0.8"), (500, "0 ○ (PAYDA!)", c["sin"], True, "1.3"), (735, "2 ●", c["cos"], False, "1.8")]
        for rx, rl, rcol, hol, rt in roots:
            parts.append(f'<line class="anim-fade" data-t0="{rt}" data-t1="2.2" x1="{rx}" y1="{y-45}" x2="{rx}" y2="{y+45}" stroke="{rcol}" stroke-width="3" stroke-dasharray="6 5"/>')
            parts.append(_dot(rx, y, rcol, 12, hollow=hol, extra=f'class="anim-fade" data-t0="{rt}" data-t1="2.2"'))
            parts.append(_lbl(rx, y + 54, rl, 23, rcol, 700, "middle", f'class="anim-fade" data-t0="{rt}" data-t1="2.2"'))
        zones = [(200, "+", c["cos"], "s2+0.4"), (382, "−", c["sin"], "s2+0.9"), (617, "+", c["cos"], "s2+1.4"), (800, "+", c["cos"], "s2+1.9")]
        for zx, zs, zc, zt in zones:
            parts.append(_lbl(zx, y - 55, zs, 46, zc, 800, "middle", f'class="anim-fade" data-t0="{zt}" data-t1="s2+2.6"'))
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Kökleri sayı doğrusuna diz</span>', "pill_2": '<span class="c-sin">Paydayı 0 yapan değer ASLA dahil edilmez!</span>'}

    # Inequalities & Log bounds (#33, #35, #43, #47)
    lbl_top = "Logaritma Tanım Bölgesi: Taban ≠ 1, İç > 0" if post_num in (35, 43, 47) else "Mutlak Değer Uzaklığı: |x − a| ≤ r"
    body = "\n".join([
        _lbl(500, 175, lbl_top, 27, c["ink"], 700, "middle", 'class="anim-fade" data-t0="0.3" data-t1="1.1"'),
        _track(320, -2, 8, 1, 7, False, False, c["cos"], "Şart 1: Alt & Üst Sınır", "0.7", "1.9"),
        _track(485, -2, 8, 2, 7, False, False, c["sin"], "Şart 2: Yasak x = 2 Hariç (○)", "s2+0.5", "s2+2.0"),
    ])
    return {"svg": _wrap_svg(body), "pill_1": '<span class="c-cos">Her koşulun aralığını çiz</span>', "pill_2": '<span class="c-sin">Kesişim kümesi çözümü verir!</span>'}


# ---------------------------------------------------------------------------
# 4. SEQUENCES (#4, #8, #12)
# ---------------------------------------------------------------------------

def _scene_sequence_anim(post_num: int) -> Dict:
    c = THEME_C
    pts = [(1, 2), (2, 4), (3, 7), (4, 11)] if post_num == 4 else (
        [(1, -1), (2, 3), (3, 7), (4, 11), (5, 15)] if post_num == 8 else [(1, 3), (2, 6), (3, 12), (4, 24)]
    )
    n_pts = len(pts)
    xs = [185 + i * (630 / max(1, n_pts - 1)) for i in range(n_pts)]
    ymax = max(y for _, y in pts) + 4
    ymin = min(0, min(y for _, y in pts) - 3)
    my = lambda v: 575 - (v - ymin) / (ymax - ymin) * 410
    coords = [(xs[i], my(y), x, y) for i, (x, y) in enumerate(pts)]
    p_str = " ".join(f"{sx:.1f},{sy:.1f}" for sx, sy, _, _ in coords)
    parts = [
        f'<line x1="120" y1="{my(0):.1f}" x2="880" y2="{my(0):.1f}" stroke="{c["axis"]}" stroke-width="2.5"/>',
        f'<polyline class="anim-draw" data-t0="0.4" data-t1="2.2" fill="none" stroke="{c["cos"]}" stroke-width="5.5" points="{p_str}"/>',
    ]
    for i, (sx, sy, nval, yval) in enumerate(coords):
        t0 = f"{0.5 + i * 0.35:.2f}"
        parts.append(_dot(sx, sy, c["cos"], 11, extra=f'class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.45:.2f}"'))
        parts.append(_lbl(sx, sy - 22, f"{yval:g}", 24, c["ink"], 700, "middle", f'class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.45:.2f}"'))
        parts.append(_lbl(sx, 628, f"n={nval}", 22, c["muted"], 600, "middle"))

    if post_num == 12:
        # Show alternating negative geometric sequence branch (-3, +6, -12, +24) in Sahne 2!
        alt_pts = [(1, -3), (2, 6), (3, -12), (4, 24)]
        alt_s = " ".join(f"{xs[i]:.1f},{my(y):.1f}" for i, (_, y) in enumerate(alt_pts))
        parts.append(f'<polyline class="anim-draw" data-t0="s2+0.4" data-t1="s2+2.1" fill="none" stroke="{c["sin"]}" stroke-width="5" stroke-dasharray="8 6" points="{alt_s}"/>')
        for i, (_, yval) in enumerate(alt_pts):
            parts.append(_dot(xs[i], my(yval), c["sin"], 10, extra='class="anim-fade" data-t0="s2+1.2" data-t1="s2+2.1"'))
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">r = +2 → Sürekli büyür</span>', "pill_2": '<span class="c-sin">r = −2 → İşaret değişir (a₂·a₄ = a₃²)!</span>'}

    if post_num == 8:
        # Arithmetic symmetry arch (2 <-> 4 -> mid 3)
        parts.append(f'<path class="anim-draw" data-t0="s2+0.5" data-t1="s2+2.0" d="M {coords[1][0]:.1f} 175 Q {coords[2][0]:.1f} 65 {coords[3][0]:.1f} 175" fill="none" stroke="{c["sin"]}" stroke-width="4.5" stroke-dasharray="7 5"/>')
        parts.append(_lbl(coords[2][0], 112, "a₂ + a₄ = 2 · a₃", 28, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+1.4" data-t1="s2+2.3"'))
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Her adımda sabit +d farkı</span>', "pill_2": '<span class="c-sin">Eşit uzak terim ortalaması = ortadaki terim!</span>'}

    # #4 Sequence domain N+
    parts.append(_lbl(500, 140, "İndisler sadece ℤ⁺ = {1, 2, 3, …}", 28, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+0.6" data-t1="s2+1.6"'))
    return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">n = 1, 2, 3… sırayla ilerler</span>', "pill_2": '<span class="c-sin">n yerine kesir veya negatif sayı konmaz!</span>'}


# ---------------------------------------------------------------------------
# 5. POWERS, RADICALS, FACTORS & ALGEBRA TILES (#1, #2, #5, #6, #10, #17, #20)
# ---------------------------------------------------------------------------

def _scene_tiles_anim(post_num: int) -> Dict:
    c = THEME_C
    if post_num == 1:
        items = [("2³", "8", c["cos"]), ("2²", "4", c["cos"]), ("2¹", "2", c["cos"]),
                 ("2⁰", "1", c["sky"]), ("2⁻¹", "½", c["sin"]), ("2⁻²", "¼", c["sin"])]
        xs = [130, 278, 426, 574, 722, 870]
        parts = [f'<line x1="90" y1="395" x2="910" y2="395" stroke="{c["axis"]}" stroke-width="3"/>']
        for i, (x, (pw, val, col)) in enumerate(zip(xs, items)):
            t0 = f"{0.35 + i * 0.28:.2f}" if i < 4 else f"s2+{0.4 + (i - 4) * 0.65:.2f}"
            parts.append(f'<g class="anim-fade" data-t0="{t0}" data-t1="{float(t0) if not t0.startswith("s2") else 0}+{0.45:.2f}" >')
            parts.pop()
            extra = f'class="anim-fade" data-t0="{t0}" data-t1="s2+1.8"' if not t0.startswith("s2") else f'class="anim-fade" data-t0="{t0}" data-t1="s2+2.3"'
            t1_val = f"{0.35 + i * 0.28 + 0.45:.2f}" if i < 4 else f"s2+{0.4 + (i - 4) * 0.65 + 0.5:.2f}"
            extra = f'class="anim-fade" data-t0="{t0}" data-t1="{t1_val}"'
            parts.append(f'<g {extra}>')
            parts.append(f'<rect x="{x-56}" y="255" width="112" height="92" rx="22" fill="{c["glass_card"]}" stroke="{col}" stroke-width="3"/>')
            parts.append(_lbl(x, 314, pw, 34, col, 800, "middle"))
            parts.append(_lbl(x, 462, val, 36, c["ink"], 800, "middle"))
            parts.append('</g>')
        parts.append(_lbl(796, 210, "Ters çevrilir!", 26, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+1.4" data-t1="s2+2.2"'))
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Üs 1 azaldıkça sayı tabana bölünür</span>', "pill_2": '<span class="c-sin">Eksi üs sayıyı NEGATİF yapmaz, ters çevirir!</span>'}

    if post_num == 5:
        parts = [
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.3"><rect x="110" y="210" width="320" height="270" rx="28" fill="{c["glass_card"]}" stroke="{c["cos"]}" stroke-width="3"/>'
            + _lbl(270, 355, "ⁿ√(aᵐ)", 58, c["cos"], 800, "middle") + _lbl(270, 425, "Kök derecesi: n", 22, c["muted"], 600, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.1" x1="455" y1="345" x2="545" y2="345" stroke="{c["sky"]}" stroke-width="6" marker-end="url(#arrSky)"/>',
            f'<g class="anim-fade" data-t0="s2+0.9" data-t1="s2+1.8"><rect x="570" y="210" width="320" height="270" rx="28" fill="{c["glass_card"]}" stroke="{c["sin"]}" stroke-width="3"/>'
            + _lbl(730, 355, "a^(m/n)", 54, c["sin"], 800, "middle") + _lbl(730, 425, "n çiftse → |a| unutma!", 22, c["sin"], 700, "middle") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Kök derecesi üssün paydasına iner</span>', "pill_2": '<span class="c-sin">Çift kökten dışarı mutlak değer |a| çıkar!</span>'}

    if post_num == 17:
        # Animated (a^2 - b^2) square cut -> shifts to become (a+b) x (a-b) rectangle
        parts = [
            f'<rect class="anim-draw" data-t0="0.2" data-t1="1.1" x="125" y="170" width="310" height="310" rx="14" fill="rgba(74,222,128,0.14)" stroke="{c["cos"]}" stroke-width="3.5"/>',
            f'<rect class="anim-fade" data-t0="0.9" data-t1="1.6" x="315" y="170" width="120" height="120" rx="10" fill="rgba(251,146,60,0.22)" stroke="{c["sin"]}" stroke-width="3" stroke-dasharray="6 5"/>',
            _lbl(100, 332, "a", 28, c["ink"], 700, "middle", 'class="anim-fade" data-t0="0.3" data-t1="0.9"'),
            _lbl(280, 514, "a", 28, c["ink"], 700, "middle", 'class="anim-fade" data-t0="0.3" data-t1="0.9"'),
            _lbl(375, 152, "b", 26, c["sin"], 700, "middle", 'class="anim-fade" data-t0="0.9" data-t1="1.5"'),
            _lbl(225, 355, "a² − b²", 38, c["cos"], 800, "middle", 'class="anim-fade" data-t0="0.5" data-t1="1.2"'),
            _lbl(375, 238, "− b²", 28, c["sin"], 700, "middle", 'class="anim-fade" data-t0="1.0" data-t1="1.7"'),
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.1" data-out0="s2+0.3" data-out1="s2+0.9">'
            f'<rect x="562" y="220" width="305" height="210" rx="16" fill="rgba(255,255,255,0.03)" stroke="{c["ghost_stroke"]}" stroke-width="2.5" stroke-dasharray="8 6"/>'
            + _lbl(714, 338, "Yeni Alan = ?", 30, c["muted"], 700, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="s2+0.25" data-t1="s2+1.0" x1="462" y1="325" x2="538" y2="325" stroke="{c["sky"]}" stroke-width="5.5" marker-end="url(#arrSky)"/>',
            f'<g class="anim-fade" data-t0="s2+0.8" data-t1="s2+1.6"><rect x="562" y="220" width="305" height="210" rx="16" fill="rgba(56,189,248,0.16)" stroke="{c["sky"]}" stroke-width="3.5"/>'
            + _lbl(714, 336, "(a − b)(a + b)", 33, c["sky"], 800, "middle")
            + _lbl(714, 198, "a + b", 26, c["ink"], 700, "middle")
            + _lbl(884, 334, "a − b", 25, c["ink"], 700, "start") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Büyük kareden küçük b² kesilir</span>', "pill_2": '<span class="c-ok">Kalan alan = (a − b) · (a + b)</span>'}

    if post_num == 20:
        # Remainder Machine P(x) / (x - a) -> P(a)
        parts = [
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.2"><rect x="105" y="260" width="230" height="170" rx="26" fill="{c["glass_card"]}" stroke="{c["cos"]}" stroke-width="3"/>'
            + _lbl(220, 342, "x − a = 0", 30, c["cos"], 800, "middle") + _lbl(220, 385, "x = a kökünü al", 21, c["muted"], 600, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="1.2" data-t1="2.0" x1="350" y1="345" x2="425" y2="345" stroke="{c["sky"]}" stroke-width="5" marker-end="url(#arrSky)"/>',
            f'<g class="anim-fade" data-t0="1.6" data-t1="2.4"><rect x="440" y="235" width="200" height="220" rx="28" fill="rgba(56,189,248,0.12)" stroke="{c["sky"]}" stroke-width="3.5"/>'
            + _lbl(540, 355, "P(a)", 48, c["sky"], 800, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.1" x1="655" y1="345" x2="725" y2="345" stroke="{c["sin"]}" stroke-width="5" marker-end="url(#arrSin)"/>',
            f'<g class="anim-fade" data-t0="s2+0.9" data-t1="s2+1.8"><rect x="740" y="260" width="175" height="170" rx="26" fill="{c["glass_card"]}" stroke="{c["sin"]}" stroke-width="3"/>'
            + _lbl(827, 340, "Kalan", 28, c["sin"], 800, "middle") + _lbl(827, 384, "= P(a)", 28, c["ink"], 700, "middle") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Böleni sıfıra eşitleyip x değerini bul</span>', "pill_2": '<span class="c-sin">Kalan = P(a) · Eğer 0 ise tam bölünür!</span>'}

    # #2, #6, #10 Primes, EBOB-EKOK Venn, Divisibility
    parts = [
        f'<circle class="anim-fade anim-move" data-t0="0.4" data-t1="1.3" data-move="0,0,50,0,s2+0.3,s2+1.6" cx="350" cy="345" r="165" fill="rgba(74,222,128,0.14)" stroke="{c["cos"]}" stroke-width="3.5"/>',
        f'<circle class="anim-fade anim-move" data-t0="0.7" data-t1="1.6" data-move="0,0,-50,0,s2+0.3,s2+1.6" cx="650" cy="345" r="165" fill="rgba(251,146,60,0.14)" stroke="{c["sin"]}" stroke-width="3.5"/>',
        _lbl(315, 345, "A Çarpanları", 24, c["cos"], 700, "middle", 'class="anim-fade" data-t0="0.9" data-t1="1.6"'),
        _lbl(685, 345, "B Çarpanları", 24, c["sin"], 700, "middle", 'class="anim-fade" data-t0="0.9" data-t1="1.6"'),
        _lbl(500, 345, "ORTAK (EBOB)", 27, c["sky"], 800, "middle", 'class="anim-fade" data-t0="s2+1.3" data-t1="s2+2.1"'),
        _lbl(500, 565, "Aralarında asal çarpanlara böl → Her kural tek tek sağlanır!", 25, c["ink"], 700, "middle", 'class="anim-fade" data-t0="s2+1.6" data-t1="s2+2.4"'),
    ]
    return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Asal çarpanlara ayırarak parçala</span>', "pill_2": '<span class="c-ok">EBOB(a,b) × EKOK(a,b) = a × b</span>'}


# ---------------------------------------------------------------------------
# 6. SETS, LOGIC, FLOWCHART, COUNTING, PROBABILITY (#13, 37, 41, 42, 45, 46, 51, 55, 77, 78, 82)
# ---------------------------------------------------------------------------

def _scene_logic_flow_anim(post_num: int) -> Dict:
    c = THEME_C
    if post_num == 13:
        shells = [
            (370, 385, 275, 235, c["sky"], "ℝ  Gerçek Sayılar", 195, 195, "0.4"),
            (350, 395, 215, 175, c["cos"], "ℚ  Rasyonel (a/b)", 225, 260, "0.8"),
            (335, 405, 150, 120, c["indigo"], "ℤ  (…−1, 0, 1…)", 260, 325, "1.2"),
            (335, 420, 86, 68, c["ink"], "ℕ (0,1,2…)", 335, 428, "1.6"),
        ]
        parts = []
        for cx, cy, rx, ry, col, lbl, tx, ty, t0 in shells:
            parts.append(f'<ellipse class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.6:.1f}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{c["ghost_fill"]}" stroke="{col}" stroke-width="3"/>')
            parts.append(_lbl(tx, ty, lbl, 21, col, 700, "middle" if tx == cx else "start", f'class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.6:.1f}"'))
        parts.append('<g class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.4">'
                     f'<rect x="680" y="210" width="245" height="310" rx="28" fill="rgba(251,146,60,0.12)" stroke="{c["sin"]}" stroke-width="3.2" stroke-dasharray="8 6"/>'
                     + _lbl(802, 272, "ℚ' (İrrasyonel)", 24, c["sin"], 800, "middle")
                     + _lbl(802, 340, "π ≈ 3,14159…", 24, c["ink"], 700, "middle")
                     + _lbl(802, 392, "√2 ≈ 1,4142…", 24, c["ink"], 700, "middle")
                     + _lbl(802, 444, "e ≈ 2,71828…", 24, c["ink"], 700, "middle") + '</g>')
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">ℕ ⊂ ℤ ⊂ ℚ iç içe büyür</span>', "pill_2": '<span class="c-sin">ℚ ile İrrasyonel (ℚ\') tamamen AYRITIR!</span>'}

    if post_num in (37, 82, 41, 45):
        # Animated flowchart / logic pathway
        nodes = [
            (500, 125, 310, 82, "Başla: Girdi / Önerme", c["sky"], "0.4"),
            (500, 315, 330, 88, "Koşul & Bağlaç Kontrolü", c["sin"], "1.2"),
            (270, 520, 270, 86, "EVET → Güncelle", c["cos"], "s2+0.5"),
            (730, 520, 270, 86, "HAYIR → Çıktı Yaz", c["indigo"], "s2+1.2"),
        ]
        parts = [
            f'<line class="anim-draw" data-t0="0.9" data-t1="1.5" x1="500" y1="166" x2="500" y2="266" stroke="{c["sky"]}" stroke-width="4" marker-end="url(#arrSky)"/>',
            f'<path class="anim-draw" data-t0="s2+0.2" data-t1="s2+1.0" d="M 380 359 L 270 359 L 270 472" fill="none" stroke="{c["cos"]}" stroke-width="4" marker-end="url(#arrCos)"/>',
            f'<path class="anim-draw" data-t0="s2+0.8" data-t1="s2+1.6" d="M 620 359 L 730 359 L 730 472" fill="none" stroke="{c["sin"]}" stroke-width="4" marker-end="url(#arrSin)"/>',
        ]
        for cx, cy, w, h, lbl, col, t0 in nodes:
            parts.append(f'<g class="anim-fade" data-t0="{t0}" data-t1="s2+2.0">'
                         f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="22" fill="{c["glass_card"]}" stroke="{col}" stroke-width="3"/>'
                         + _lbl(cx, cy + 9, lbl, 24, col, 700, "middle") + '</g>')
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-ok">Adımları sırasıyla ok yönünde izle</span>', "pill_2": '<span class="c-sin">Tek bir dal veya değil işareti sonucu tersler!</span>'}

    if post_num in (51, 55):
        # Composition pipeline x -> g box -> f box -> f(g(x))
        parts = [
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.1"><rect x="100" y="255" width="210" height="175" rx="26" fill="{c["glass_card"]}" stroke="{c["cos"]}" stroke-width="3"/>'
            + _lbl(205, 340, "İç Kutu: g(x)", 28, c["cos"], 800, "middle") + _lbl(205, 385, "Önce çalışır!", 21, c["muted"], 600, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="1.1" data-t1="1.9" x1="325" y1="342" x2="405" y2="342" stroke="{c["sky"]}" stroke-width="5.5" marker-end="url(#arrSky)"/>',
            f'<g class="anim-fade" data-t0="1.5" data-t1="2.3"><rect x="420" y="255" width="210" height="175" rx="26" fill="{c["glass_card"]}" stroke="{c["sin"]}" stroke-width="3"/>'
            + _lbl(525, 340, "Dış Kutu: f(·)", 28, c["sin"], 800, "middle") + _lbl(525, 385, "Çıktıyı alır!", 21, c["muted"], 600, "middle") + '</g>',
            f'<line class="anim-draw" data-t0="s2+0.4" data-t1="s2+1.2" x1="645" y1="342" x2="715" y2="342" stroke="{c["sky"]}" stroke-width="5.5" marker-end="url(#arrSky)"/>',
            f'<g class="anim-fade" data-t0="s2+1.0" data-t1="s2+1.9"><rect x="730" y="255" width="190" height="175" rx="26" fill="rgba(56,189,248,0.14)" stroke="{c["sky"]}" stroke-width="3"/>'
            + _lbl(825, 352, "(f ∘ g)(x)", 32, c["sky"], 800, "middle") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Bileşke sağdan sola (iç → dış) işler</span>', "pill_2": '<span class="c-sin">(f ∘ g)(x) ≠ (g ∘ f)(x) · Ortak tanım şart!</span>'}

    if post_num in (42, 46):
        parts = [
            f'<g class="anim-fade" data-t0="0.5" data-t1="1.4"><rect x="95" y="185" width="375" height="350" rx="28" fill="{c["glass_card"]}" stroke="{c["cos"]}" stroke-width="3"/>'
            + _lbl(282, 252, "PERMÜTASYON P(n,r)", 26, c["cos"], 800, "middle")
            + _lbl(282, 330, "AB ≠ BA  (Sıra Önemli)", 26, c["ink"], 700, "middle")
            + _lbl(282, 450, "VE → Çarpılır (×)", 28, c["cos"], 700, "middle") + '</g>',
            f'<g class="anim-fade" data-t0="s2+0.5" data-t1="s2+1.5"><rect x="530" y="185" width="375" height="350" rx="28" fill="{c["glass_card"]}" stroke="{c["sin"]}" stroke-width="3"/>'
            + _lbl(717, 252, "KOMBİNASYON C(n,r)", 26, c["sin"], 800, "middle")
            + _lbl(717, 330, "{A, B} = {B, A}  (Seçim)", 26, c["ink"], 700, "middle")
            + _lbl(717, 450, "VEYA → Toplanır (+)", 28, c["sin"], 700, "middle") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Sıra önemliyse Permütasyon</span>', "pill_2": '<span class="c-sin">Sadece grup seçiyorsan Kombinasyon!</span>'}

    # Probability & Conditional (#77, #78)
    parts = [
        f'<rect class="anim-fade" data-t0="0.4" data-t1="1.2" x="150" y="165" width="700" height="400" rx="34" fill="{c["ghost_fill"]}" stroke="{c["axis"]}" stroke-width="3"/>',
        _lbl(220, 218, "Örnek Uzay (E)", 25, c["muted"], 700, "start", 'class="anim-fade" data-t0="0.5" data-t1="1.2"'),
        f'<circle class="anim-fade" data-t0="0.9" data-t1="1.8" cx="420" cy="380" r="145" fill="rgba(74,222,128,0.16)" stroke="{c["cos"]}" stroke-width="3.5"/>',
        f'<circle class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.4" cx="585" cy="380" r="145" fill="rgba(251,146,60,0.16)" stroke="{c["sin"]}" stroke-width="3.5"/>',
        _lbl(502, 388, "A ∩ B", 34, c["ink"], 800, "middle", 'class="anim-fade" data-t0="s2+1.1" data-t1="s2+1.9"'),
    ]
    return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Olasılık = İstenen / Tüm Durum</span>', "pill_2": '<span class="c-sin">Koşullu olasılıkta payda DARALIR!</span>'}


# ---------------------------------------------------------------------------
# 7. TRIANGLES, POLYGONS, CIRCLES, SOLIDS, STATS
# ---------------------------------------------------------------------------

def _scene_triangle_anim(post_num: int) -> Dict:
    c = THEME_C
    if post_num in (50, 69):
        # Right triangle + animated altitude h (Euclid h^2 = p*k)
        parts = [
            f'<polygon class="anim-draw" data-t0="0.3" data-t1="1.5" points="160,545 840,545 385,175" fill="rgba(74,222,128,0.12)" stroke="{c["cos"]}" stroke-width="5" stroke-linejoin="round"/>',
            f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.4" x1="385" y1="175" x2="385" y2="545" stroke="{c["sin"]}" stroke-width="5.5" stroke-dasharray="9 6"/>',
            f'<rect class="anim-fade" data-t0="s2+1.2" data-t1="s2+1.8" x="385" y="517" width="28" height="28" fill="none" stroke="{c["sin"]}" stroke-width="3"/>',
            _lbl(140, 585, "B", 26, c["ink"], 700, "middle"),
            _lbl(860, 585, "C", 26, c["ink"], 700, "middle"),
            _lbl(385, 145, "A (90°)", 26, c["ink"], 700, "middle"),
            _lbl(245, 345, "9", 30, c["cos"], 800, "end", 'class="anim-fade" data-t0="1.1" data-t1="1.8"'),
            _lbl(640, 345, "12", 30, c["cos"], 800, "start", 'class="anim-fade" data-t0="1.3" data-t1="2.0"'),
            _lbl(408, 375, "h", 32, c["sin"], 800, "start", 'class="anim-fade" data-t0="s2+1.2" data-t1="s2+1.9"'),
            _lbl(500, 595, "Hipotenüs = 15", 26, c["sky"], 700, "middle", 'class="anim-fade" data-t0="s2+1.5" data-t1="s2+2.3"'),
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Dik üçgen: a² + b² = c²</span>', "pill_2": '<span class="c-sin">Dikten dik inerse h² = p·k &amp; a·b = c·h</span>'}

    # General Triangle / Similarity / Medians / Tales (#49, 53, 58, 61, 62, 65, 81)
    parts = [
        f'<polygon class="anim-draw" data-t0="0.3" data-t1="1.6" points="180,555 820,555 430,155" fill="rgba(74,222,128,0.12)" stroke="{c["cos"]}" stroke-width="5" stroke-linejoin="round"/>',
        f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.4" x1="305" y1="355" x2="625" y2="355" stroke="{c["sin"]}" stroke-width="5" stroke-dasharray="8 6"/>',
        _lbl(155, 585, "B", 26, c["ink"], 700, "middle"),
        _lbl(845, 585, "C", 26, c["ink"], 700, "middle"),
        _lbl(430, 125, "A", 26, c["ink"], 700, "middle"),
        _lbl(465, 340, "Orta / Benzerlik Kesimi", 24, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+1.2" data-t1="s2+2.1"'),
        _lbl(430, 238, "72°", 25, c["sky"], 700, "middle", 'class="anim-fade" data-t0="1.2" data-t1="1.9"'),
    ]
    pill2 = '<span class="c-sin">Benzerlik oranı k ise alan oranı k²!</span>' if post_num in (65, 81) else (
        '<span class="c-sin">|b − c| &lt; a &lt; b + c</span>' if post_num == 53 else '<span class="c-sin">Büyük açının karşısında uzun kenar durur!</span>'
    )
    return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Üçgen içi &amp; kenar ilişkisi</span>', "pill_2": pill2}


def _scene_polygon_circle_anim(post_num: int) -> Dict:
    c = THEME_C
    if post_num == 57:
        # 90-degree clockwise coordinate rotation B(-4,3) -> B'(3,4)
        svg = _make_curve_plot(
            (-5.5, 5.5), (-5.0, 5.5),
            curves_spec=[],
            dots=[
                {"x": -4, "y": 3, "col": c["cos"], "label": "B(−4, 3)", "dx": -14, "anchor": "end", "t0": "0.6", "t1": "1.3"},
                {"x": 3, "y": 4, "col": c["sin"], "label": "B'(3, 4)", "dx": 14, "t0": "s2+1.3", "t1": "s2+2.0"},
            ],
            lines=[{"p0": (-4, 3), "p1": (3, 4), "col": c["sky"], "marker": "arrSky", "t0": "s2+0.3", "t1": "s2+1.4"}],
        )
        return {"svg": svg, "pill_1": '<span class="c-cos">Başlangıç noktası: (x, y)</span>', "pill_2": '<span class="c-sin">Saat yönü 90° → (y, −x) olur!</span>'}

    if post_num in (68, 72):
        # Animated Sector / Tangent Angle on Circle
        cx, cy, R = 500, 385, 210
        deg = 60 if post_num == 72 else 130
        rad = math.radians(deg)
        px, py = cx + R * math.cos(rad), cy - R * math.sin(rad)
        parts = [
            f'<circle class="anim-draw" data-t0="0.3" data-t1="1.5" cx="{cx}" cy="{cy}" r="{R}" fill="url(#cGlow)" stroke="{c["ink"]}" stroke-width="4"/>',
            f'<path class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.5" d="M {cx} {cy} L {cx+R} {cy} A {R} {R} 0 0 0 {px:.1f} {py:.1f} Z" fill="rgba(251,146,60,0.28)" stroke="{c["sin"]}" stroke-width="4"/>',
            _dot(cx, cy, c["ink"], 8),
            _lbl(cx + 100, cy - 42, f"α = {deg}°", 28, c["sin"], 800, "middle", 'class="anim-fade" data-t0="s2+1.1" data-t1="s2+1.9"'),
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Tam daire = 360° ve πr²</span>', "pill_2": '<span class="c-sin">Dilim oranı = α / 360°</span>' if post_num == 72 else '<span class="c-sin">Teğet açısı + küçük yay = 180°</span>'}

    if post_num in (75, 83):
        # Regular hexagon / polygon with radiating triangles
        n = 8 if post_num == 75 else 6
        cx, cy, R = 500, 385, 215
        pts = [(cx + R * math.cos(2 * math.pi * i / n - math.pi / 2), cy + R * math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
        p_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        parts = [
            f'<polygon class="anim-draw" data-t0="0.3" data-t1="1.6" points="{p_str}" fill="rgba(74,222,128,0.12)" stroke="{c["cos"]}" stroke-width="4.5" stroke-linejoin="round"/>',
            f'<polygon class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.5" points="{cx},{cy} {pts[0][0]:.1f},{pts[0][1]:.1f} {pts[1][0]:.1f},{pts[1][1]:.1f}" fill="rgba(251,146,60,0.28)" stroke="{c["sin"]}" stroke-width="3.5"/>',
            _dot(cx, cy, c["sin"], 9),
            _lbl(cx, cy + 56, f"{n} eşit dilim (360° / {n})", 26, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+1.2" data-t1="s2+2.1"'),
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Dış açılar toplamı daima 360°</span>', "pill_2": '<span class="c-sin">Düzgün altıgen = 6 eşkenar üçgen!</span>' if post_num == 83 else '<span class="c-sin">1 dış açı = 360° / n</span>'}

    # Quadrilaterals & Diagonals (#59, 63, 67, 71)
    parts = [
        f'<polygon class="anim-draw" data-t0="0.3" data-t1="1.5" points="280,175 720,175 840,545 160,545" fill="rgba(74,222,128,0.12)" stroke="{c["cos"]}" stroke-width="4.5" stroke-linejoin="round"/>',
        f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.5" x1="220" y1="360" x2="780" y2="360" stroke="{c["sin"]}" stroke-width="5.5"/>' if post_num == 63 else (
            f'<line class="anim-draw" data-t0="s2+0.3" data-t1="s2+1.3" x1="280" y1="175" x2="840" y2="545" stroke="{c["sin"]}" stroke-width="4.5" stroke-dasharray="8 6"/>'
            f'<line class="anim-draw" data-t0="s2+0.9" data-t1="s2+1.9" x1="720" y1="175" x2="160" y2="545" stroke="{c["sky"]}" stroke-width="4.5" stroke-dasharray="8 6"/>'
        ),
        _lbl(500, 145, "Üst Taban (c)", 24, c["muted"], 700, "middle"),
        _lbl(500, 595, "Alt Taban (a)", 24, c["muted"], 700, "middle"),
    ]
    return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Dörtgende köşegen ve tabanlar</span>', "pill_2": '<span class="c-sin">Orta taban = (a+c)/2 · Dik köşegen: e·f/2</span>'}


def _scene_solids_stats_anim(post_num: int) -> Dict:
    c = THEME_C
    if post_num == 84:
        # Isometric 3D prism box with all depth edges + base diagonal + glowing 3D space diagonal
        parts = [
            f'<polygon class="anim-draw" data-t0="0.3" data-t1="1.2" points="360,160 720,160 720,450 360,450" fill="rgba(165,180,252,0.04)" stroke="{c["muted"]}" stroke-width="2.5" stroke-dasharray="7 5"/>',
            '<line class="anim-draw" data-t0="0.4" data-t1="1.3" x1="250" y1="260" x2="360" y2="160" stroke="#94A3B8" stroke-width="2.8"/>',
            '<line class="anim-draw" data-t0="0.45" data-t1="1.35" x1="610" y1="260" x2="720" y2="160" stroke="#94A3B8" stroke-width="2.8"/>',
            '<line class="anim-draw" data-t0="0.5" data-t1="1.4" x1="610" y1="550" x2="720" y2="450" stroke="#94A3B8" stroke-width="2.8"/>',
            '<line class="anim-draw" data-t0="0.55" data-t1="1.45" x1="250" y1="550" x2="360" y2="450" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="7 5"/>',
            f'<polygon class="anim-draw" data-t0="0.6" data-t1="1.6" points="250,260 610,260 610,550 250,550" fill="rgba(74,222,128,0.09)" stroke="{c["ink"]}" stroke-width="3.8"/>',
            '<line class="anim-draw" data-t0="0.9" data-t1="1.7" x1="250" y1="550" x2="720" y2="450" stroke="#38BDF8" stroke-width="4" stroke-dasharray="7 5"/>',
            '<line class="anim-draw" data-t0="s2+0.4" data-t1="s2+1.8" x1="250" y1="550" x2="720" y2="160" stroke="#FB923C" stroke-width="6.5" stroke-linecap="round"/>',
            _dot(250, 550, c["sin"], 10),
            _dot(720, 160, c["sin"], 10),
            _lbl(485, 322, "d = √(a² + b² + c²)", 30, c["sin"], 800, "middle", 'class="anim-fade" data-t0="s2+1.5" data-t1="s2+2.3"'),
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-ok">Taban köşegeni: √(a² + b²)</span>', "pill_2": '<span class="c-sin">Cisim köşegeni = √(a² + b² + c²)</span>'}

    if post_num == 76:
        # Cylinder vs 1/3 Cone side-by-side animated comparison
        parts = [
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.3"><rect x="190" y="165" width="210" height="360" fill="rgba(74,222,128,0.12)"/>'
            f'<ellipse cx="295" cy="525" rx="105" ry="30" fill="rgba(74,222,128,0.22)" stroke="{c["cos"]}" stroke-width="3.5"/>'
            f'<line x1="190" y1="165" x2="190" y2="525" stroke="{c["cos"]}" stroke-width="3.5"/>'
            f'<line x1="400" y1="165" x2="400" y2="525" stroke="{c["cos"]}" stroke-width="3.5"/>'
            f'<ellipse cx="295" cy="165" rx="105" ry="30" fill="rgba(74,222,128,0.16)" stroke="{c["cos"]}" stroke-width="3.5"/>'
            + _lbl(295, 600, "V = πr²h", 28, c["cos"], 800, "middle") + '</g>',
            f'<g class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.5"><ellipse cx="705" cy="525" rx="105" ry="30" fill="rgba(251,146,60,0.22)" stroke="{c["sin"]}" stroke-width="3.5"/>'
            f'<polygon points="705,165 600,525 810,525" fill="rgba(251,146,60,0.14)" stroke="{c["sin"]}" stroke-width="3.5" stroke-linejoin="round"/>'
            + _lbl(705, 600, "V = ⅓ · πr²h", 28, c["sin"], 800, "middle") + '</g>',
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Silindir Hacmi = Taban × h</span>', "pill_2": '<span class="c-sin">Sivri uçlu cisimlerde daima ÷3!</span>'}

    if post_num == 80:
        # 200 TL -> +25% (250 TL) -> -20% (200 TL)
        parts = [
            f'<g class="anim-fade" data-t0="0.4" data-t1="1.2"><rect x="145" y="255" width="210" height="150" rx="26" fill="{c["glass_card"]}" stroke="{c["cos"]}" stroke-width="3"/>'
            + _lbl(250, 342, "200 TL", 34, c["cos"], 800, "middle") + '</g>',
            f'<path class="anim-draw" data-t0="1.1" data-t1="2.0" d="M 365 250 Q 500 135 635 250" fill="none" stroke="{c["cos"]}" stroke-width="4.5" marker-end="url(#arrCos)"/>',
            _lbl(500, 175, "+%25 Artış (×1,25)", 26, c["cos"], 700, "middle", 'class="anim-fade" data-t0="1.3" data-t1="2.0"'),
            f'<g class="anim-fade" data-t0="1.8" data-t1="2.5"><rect x="645" y="255" width="210" height="150" rx="26" fill="{c["glass_card"]}" stroke="{c["sin"]}" stroke-width="3"/>'
            + _lbl(750, 342, "250 TL", 34, c["sin"], 800, "middle") + '</g>',
            f'<path class="anim-draw" data-t0="s2+0.4" data-t1="s2+1.6" d="M 635 415 Q 500 530 365 415" fill="none" stroke="{c["sin"]}" stroke-width="4.5" marker-end="url(#arrSin)"/>',
            _lbl(500, 515, "−%20 İndirim (×0,80) → Başa Döndü!", 26, c["sin"], 700, "middle", 'class="anim-fade" data-t0="s2+1.2" data-t1="s2+2.1"'),
        ]
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">%25 artış yeni taban oluşturur</span>', "pill_2": '<span class="c-sin">İndirim büyüyen 250 TL üzerinden alınır!</span>'}

    # Boxplot & Scatter Correlation (#73, #74, #79)
    if post_num == 73:
        vals = [4, 6, 8, 8, 9, 13, 15]
        xs = [155, 270, 385, 500, 615, 730, 845]
        parts = [
            f'<rect class="anim-fade" data-t0="s2+0.4" data-t1="s2+1.4" x="245" y="245" width="510" height="145" rx="22" fill="rgba(74,222,128,0.14)" stroke="{c["cos"]}" stroke-width="3.5"/>',
            f'<line class="anim-draw" data-t0="s2+0.9" data-t1="s2+1.6" x1="500" y1="245" x2="500" y2="390" stroke="{c["sin"]}" stroke-width="5.5"/>',
            _lbl(270, 218, "Q₁ = 6", 25, c["cos"], 700, "middle", 'class="anim-fade" data-t0="s2+1.1" data-t1="s2+1.8"'),
            _lbl(500, 212, "Q₂ Ortanca = 8", 27, c["sin"], 800, "middle", 'class="anim-fade" data-t0="s2+1.1" data-t1="s2+1.8"'),
            _lbl(730, 218, "Q₃ = 13", 25, c["cos"], 700, "middle", 'class="anim-fade" data-t0="s2+1.1" data-t1="s2+1.8"'),
        ]
        for i, (x, v) in enumerate(zip(xs, vals)):
            col = c["sin"] if i in (1, 3, 5) else c["cos"]
            t0 = f"{0.4 + i * 0.2:.2f}"
            parts.append(_dot(x, 455, col, 12, extra=f'class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.4:.2f}"'))
            parts.append(_lbl(x, 512, str(v), 28, c["ink"], 800, "middle", f'class="anim-fade" data-t0="{t0}" data-t1="{float(t0)+0.4:.2f}"'))
        return {"svg": _wrap_svg("\n".join(parts)), "pill_1": '<span class="c-cos">Önce verileri küçükten büyüğe diz</span>', "pill_2": '<span class="c-sin">Ortanca (Q₂) uç değerden ETKİLENMEZ!</span>'}

    # Scatter r = -0.89 vs +0.42 (#74, #79)
    svg = _make_curve_plot(
        (0, 8), (0, 8),
        curves_spec=[],
        dots=[{"x": x, "y": 7.5 - 0.85 * x + (0.2 if x % 2 else -0.2), "col": c["sin"], "t0": f"{0.4 + i * 0.25:.2f}", "t1": f"{0.8 + i * 0.25:.2f}"} for i, x in enumerate([1, 2, 3, 4, 5, 6, 7])],
        lines=[{"p0": (0.8, 6.9), "p1": (7.2, 1.3), "col": c["cos"], "t0": "s2+0.4", "t1": "s2+1.5"}],
        labels=[{"x": 4.5, "y": 6.2, "text": "r = −0,89 (Çok Güçlü Ters!)", "col": c["sin"], "size": 28, "t0": "s2+1.2", "t1": "s2+2.0"}],
    )
    return {"svg": svg, "pill_1": '<span class="c-cos">Noktalar tek çizgiye sıkışıyorsa ilişki güçlüdür</span>', "pill_2": '<span class="c-sin">Eksi (−) işaret zayıflık değil, TERS yöndür!</span>'}


def render_animated_scene(post_num: int) -> Dict:
    """Dispatch any Maarif curriculum post_num (1..84) to its bespoke animated SVG scene."""
    if post_num in (3, 7, 11, 15, 23, 54):
        return _scene_unit_circle_anim(post_num)
    if post_num in (9, 24, 33, 35, 38, 43, 47):
        return _scene_interval_anim(post_num)
    if post_num in (4, 8, 12):
        return _scene_sequence_anim(post_num)
    if post_num in (1, 2, 5, 6, 10, 17, 20):
        return _scene_tiles_anim(post_num)
    if post_num in (13, 37, 41, 42, 45, 46, 51, 55, 77, 78, 82):
        return _scene_logic_flow_anim(post_num)
    if post_num in (49, 50, 53, 58, 61, 62, 65, 69, 81):
        return _scene_triangle_anim(post_num)
    if post_num in (57, 59, 63, 67, 68, 71, 72, 75, 83):
        return _scene_polygon_circle_anim(post_num)
    if post_num in (73, 74, 76, 79, 80, 84):
        return _scene_solids_stats_anim(post_num)
    return _scene_curve_anim(post_num)
