"""Parametric Açık Editoryal Stüdyo mathematical SVG generator covering Maarif Posts #1-#84."""

import math
from typing import Callable, Dict, List, Optional, Tuple

PALETTE = {
    "ink": "#0F172A",
    "sub": "#475569",
    "muted": "#64748B",
    "axis": "rgba(100,116,139,0.34)",
    "grid": "rgba(148,163,184,0.18)",
    "blue": "#2563EB",
    "blue_soft": "rgba(37,99,235,0.14)",
    "red": "#E11D48",
    "red_soft": "#FFF1F2",
    "red_bd": "#FECDD3",
    "green": "#059669",
    "green_soft": "#ECFDF5",
    "green_bd": "#A7F3D0",
    "amber": "#D97706",
    "amber_soft": "#FFFBEB",
    "amber_bd": "#FDE68A",
    "violet": "#7C3AED",
    "violet_soft": "#F5F3FF",
    "card": "#FFFFFF",
}


def _svg_wrap(body: str, w: int = 880, h: int = 560, extra_defs: str = "") -> str:
    return f"""<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="glowCurve" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PALETTE['blue']}"/>
    </marker>
    <marker id="arrRed" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PALETTE['red']}"/>
    </marker>
    <marker id="arrAmber" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PALETTE['amber']}"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PALETTE['green']}"/>
    </marker>
    <marker id="arrInk" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="{PALETTE['ink']}"/>
    </marker>
    <marker id="arrAxis" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
      <path d="M 0 2 L 10 5 L 0 8 z" fill="{PALETTE['muted']}"/>
    </marker>
    {extra_defs}
  </defs>
  {body}
</svg>"""


def _halo_text(x: float, y: float, text: str, size: int = 22, color: str = "#0F172A",
               weight: int = 700, anchor: str = "start") -> str:
    safe = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
        f'font-weight="{weight}" fill="{color}" paint-order="stroke" stroke="#FFFFFF" '
        f'stroke-width="8" stroke-linejoin="round">{safe}</text>'
    )


def _pill(x: float, y: float, title: str, subtitle: str = "", color: str = "#2563EB",
          bg: str = "#FFFFFF", bd: str = "#BFDBFE", w: int = 250) -> str:
    h = 74 if subtitle else 44
    t_safe = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s_safe = subtitle.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    sub_el = f'<text x="18" y="54" font-size="18" font-weight="500" fill="{PALETTE["sub"]}">{s_safe}</text>' if subtitle else ""
    ty = 31 if subtitle else 29
    return (
        f'<g transform="translate({x:.1f}, {y:.1f})">'
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="16" fill="{bg}" stroke="{bd}" stroke-width="1.6"/>'
        f'<text x="18" y="{ty}" font-size="21" font-weight="700" fill="{color}">{t_safe}</text>'
        f'{sub_el}</g>'
    )


def _dot(x: float, y: float, color: str = "#E11D48", r: float = 9.5, hollow: bool = False) -> str:
    if hollow:
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#FFFFFF" stroke="{color}" stroke-width="3.5"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="#FFFFFF" stroke-width="3"/>'


# ---------------------------------------------------------------------------
# 1. FUNCTION / CURVE / CALCULUS PLOTTER
# ---------------------------------------------------------------------------

def draw_function_plot(
    curves: List[Dict],
    x_range: Tuple[float, float] = (-4, 4),
    y_range: Tuple[float, float] = (-3, 6),
    v_asym: Optional[List[Tuple[float, str]]] = None,
    h_asym: Optional[List[Tuple[float, str]]] = None,
    points: Optional[List[Dict]] = None,
    arrows: Optional[List[Dict]] = None,
    pills: Optional[List[Dict]] = None,
    labels: Optional[List[Dict]] = None,
    show_grid: bool = False,
) -> str:
    px0, px1, py0, py1 = 85, 795, 52, 505
    x0, x1 = x_range
    y0, y1 = y_range

    def mx(x): return px0 + (x - x0) / (x1 - x0) * (px1 - px0)
    def my(y): return py1 - (y - y0) / (y1 - y0) * (py1 - py0)

    parts = []
    if show_grid:
        for gx in range(int(math.ceil(x0)), int(math.floor(x1)) + 1):
            parts.append(f'<line x1="{mx(gx):.1f}" y1="{py0}" x2="{mx(gx):.1f}" y2="{py1}" stroke="{PALETTE["grid"]}" stroke-width="1"/>')
        for gy in range(int(math.ceil(y0)), int(math.floor(y1)) + 1):
            parts.append(f'<line x1="{px0}" y1="{my(gy):.1f}" x2="{px1}" y2="{my(gy):.1f}" stroke="{PALETTE["grid"]}" stroke-width="1"/>')

    # Axes
    if y0 <= 0 <= y1:
        parts.append(f'<line x1="{px0 - 15}" y1="{my(0):.1f}" x2="{px1 + 20}" y2="{my(0):.1f}" stroke="{PALETTE["axis"]}" stroke-width="2.2" marker-end="url(#arrAxis)"/>')
        parts.append(_halo_text(px1 + 14, my(0) - 12, "x", 18, PALETTE["muted"], 600, "end"))
    if x0 <= 0 <= x1:
        parts.append(f'<line x1="{mx(0):.1f}" y1="{py1 + 15}" x2="{mx(0):.1f}" y2="{py0 - 18}" stroke="{PALETTE["axis"]}" stroke-width="2.2" marker-end="url(#arrAxis)"/>')
        parts.append(_halo_text(mx(0) + 14, py0 - 4, "y", 18, PALETTE["muted"], 600, "start"))

    # Asymptotes (vertical / horizontal — never use filter!)
    for ax_val, lbl in (v_asym or []):
        sx = mx(ax_val)
        parts.append(f'<line x1="{sx:.1f}" y1="{py0}" x2="{sx:.1f}" y2="{py1}" stroke="{PALETTE["red"]}" stroke-width="10" opacity="0.10"/>')
        parts.append(f'<line x1="{sx:.1f}" y1="{py0}" x2="{sx:.1f}" y2="{py1}" stroke="{PALETTE["red"]}" stroke-width="3" stroke-dasharray="9 7"/>')
        if lbl:
            parts.append(f'<rect x="{sx - 44:.1f}" y="{py1 + 12}" width="88" height="32" rx="10" fill="{PALETTE["red_soft"]}"/>')
            parts.append(f'<text x="{sx:.1f}" y="{py1 + 35}" text-anchor="middle" font-size="19" font-weight="700" fill="{PALETTE["red"]}">{lbl}</text>')

    for ay_val, lbl in (h_asym or []):
        sy = my(ay_val)
        parts.append(f'<line x1="{px0}" y1="{sy:.1f}" x2="{px1}" y2="{sy:.1f}" stroke="{PALETTE["amber"]}" stroke-width="3" stroke-dasharray="9 7"/>')
        if lbl:
            parts.append(_halo_text(px0 + 12, sy - 12, lbl, 20, PALETTE["amber"], 700, "start"))

    # Curves (split across discontinuities automatically!)
    extra_defs = []
    for idx, c in enumerate(curves):
        fn: Callable[[float], Optional[float]] = c["fn"]
        ca, cb = c.get("domain", (x0, x1))
        col = c.get("color", PALETTE["blue"])
        sw = c.get("width", 5.8)
        dashed = ' stroke-dasharray="10 8"' if c.get("dashed") else ""
        filt = ' filter="url(#glowCurve)"' if c.get("glow", not c.get("dashed")) else ""
        fill_grad = c.get("fill", False)

        segments = []
        curr_seg = []
        steps = c.get("steps", 180)
        for i in range(steps + 1):
            xv = ca + (cb - ca) * (i / steps)
            try:
                yv = fn(xv)
            except Exception:
                yv = None
            if yv is not None and math.isfinite(yv) and (y0 - 0.1) <= yv <= (y1 + 0.1):
                sx, sy = mx(xv), my(yv)
                if curr_seg and abs(sy - curr_seg[-1][1]) > 140:
                    segments.append(curr_seg)
                    curr_seg = []
                curr_seg.append((sx, sy))
            else:
                if len(curr_seg) > 1:
                    segments.append(curr_seg)
                curr_seg = []
        if len(curr_seg) > 1:
            segments.append(curr_seg)

        if fill_grad and segments:
            gid = f"fg_{idx}"
            extra_defs.append(
                f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0%" stop-color="{col}" stop-opacity="0.20"/>'
                f'<stop offset="100%" stop-color="{col}" stop-opacity="0.02"/>'
                f'</linearGradient>'
            )
            base_y = my(max(min(0, y1), y0))
            for seg in segments:
                poly = f"{seg[0][0]:.1f},{base_y:.1f} " + " ".join(f"{x:.1f},{y:.1f}" for x, y in seg) + f" {seg[-1][0]:.1f},{base_y:.1f}"
                parts.append(f'<polygon points="{poly}" fill="url(#{gid})"/>')

        for seg in segments:
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in seg)
            parts.append(f'<polyline fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{dashed}{filt} points="{pts_str}"/>')

    # Vector arrows
    for ar in (arrows or []):
        x_a, y_a = mx(ar["from"][0]), my(ar["from"][1])
        x_b, y_b = mx(ar["to"][0]), my(ar["to"][1])
        col = ar.get("color", PALETTE["amber"])
        mk = ar.get("marker", "arrAmber")
        parts.append(f'<line x1="{x_a:.1f}" y1="{y_a:.1f}" x2="{x_b:.1f}" y2="{y_b:.1f}" stroke="{col}" stroke-width="4" marker-end="url(#{mk})"/>')
        if ar.get("label"):
            parts.append(_halo_text((x_a + x_b) / 2, (y_a + y_b) / 2 + ar.get("dy", -12), ar["label"], 20, col, 700, "middle"))

    # Highlight points
    for pt in (points or []):
        sx, sy = mx(pt["x"]), my(pt["y"])
        col = pt.get("color", PALETTE["red"])
        parts.append(_dot(sx, sy, color=col, r=pt.get("r", 9.5), hollow=pt.get("hollow", False)))
        if pt.get("label"):
            parts.append(_halo_text(
                sx + pt.get("dx", 14),
                sy + pt.get("dy", -12),
                pt["label"],
                pt.get("size", 21),
                col,
                700,
                pt.get("anchor", "start"),
            ))

    for lb in (labels or []):
        parts.append(_halo_text(mx(lb["x"]), my(lb["y"]), lb["text"], lb.get("size", 23), lb.get("color", PALETTE["blue"]), 700, lb.get("anchor", "middle")))

    for pl in (pills or []):
        parts.append(_pill(pl["x"], pl["y"], pl["title"], pl.get("sub", ""), pl.get("color", PALETTE["blue"]), pl.get("bg", "#FFFFFF"), pl.get("bd", "#BFDBFE"), pl.get("w", 240)))

    return _svg_wrap("\n".join(parts), 880, 560, "\n".join(extra_defs))


# ---------------------------------------------------------------------------
# 2. UNIT CIRCLE / TRIGONOMETRY STUDIO
# ---------------------------------------------------------------------------

def draw_unit_circle(
    rays: List[Dict],
    show_quadrants: bool = False,
    show_tangent_wall: bool = False,
    hline: bool = False,
    pills: Optional[List[Dict]] = None,
    top_note: str = "",
) -> str:
    cx, cy, R = 290 if pills else 440, 325 if show_tangent_wall else 285, 165
    parts = [
        f'<defs><radialGradient id="ucFill" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#2563EB" stop-opacity="0.02"/><stop offset="100%" stop-color="#2563EB" stop-opacity="0.11"/></radialGradient></defs>',
        f'<line x1="{cx - R - 48}" y1="{cy}" x2="{cx + R + 70}" y2="{cy}" stroke="{PALETTE["axis"]}" stroke-width="2.2" marker-end="url(#arrAxis)"/>',
        f'<line x1="{cx}" y1="{cy + R + 45}" x2="{cx}" y2="{cy - R - 55}" stroke="{PALETTE["axis"]}" stroke-width="2.2" marker-end="url(#arrAxis)"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#ucFill)" stroke="{PALETTE["ink"]}" stroke-width="3.2"/>',
    ]
    if top_note:
        parts.append(_halo_text(440, 38, top_note, 21, PALETTE["sub"], 600, "middle"))

    if show_quadrants:
        q_pos = [(1, -1, "I. Bölge", "+, +", PALETTE["green"]), (-1, -1, "II. Bölge", "−, +", PALETTE["blue"]),
                 (-1, 1, "III. Bölge", "−, −", PALETTE["red"]), (1, 1, "IV. Bölge", "+, −", PALETTE["amber"])]
        for sx, sy, qname, signs, qcol in q_pos:
            parts.append(_halo_text(cx + sx * 86, cy + sy * 78, qname, 19, qcol, 700, "middle"))
            parts.append(_halo_text(cx + sx * 86, cy + sy * 78 + 26, f"({signs})", 18, PALETTE["sub"], 600, "middle"))

    if show_tangent_wall:
        wx = cx + R
        parts.append(f'<line x1="{wx}" y1="{cy + R + 40}" x2="{wx}" y2="70" stroke="{PALETTE["ink"]}" stroke-width="2.8" stroke-dasharray="9 7" opacity="0.75"/>')
        parts.append(f'<line x1="{wx}" y1="150" x2="{wx}" y2="48" stroke="{PALETTE["red"]}" stroke-width="11" opacity="0.16"/>')
        parts.append(f'<line x1="{wx}" y1="150" x2="{wx}" y2="44" stroke="{PALETTE["red"]}" stroke-width="4" marker-end="url(#arrRed)"/>')
        parts.append(_halo_text(wx + 12, cy + R + 32, "x = 1 Teğet", 19, PALETTE["sub"], 600, "start"))

    if hline:
        parts.append(f'<line x1="{cx - R - 20}" y1="{cy}" x2="{cx + R + 20}" y2="{cy}" stroke="{PALETTE["red"]}" stroke-width="2.5" stroke-dasharray="7 5"/>')

    for ray in rays:
        deg = ray["deg"]
        rad = math.radians(deg)
        col = ray.get("color", PALETTE["blue"])
        px, py = cx + R * math.cos(rad), cy - R * math.sin(rad)
        if ray.get("wedge"):
            large = 1 if abs(deg) > 180 else 0
            sweep = 0 if deg >= 0 else 1
            parts.append(f'<path d="M {cx} {cy} L {cx + R} {cy} A {R} {R} 0 {large} {sweep} {px:.1f} {py:.1f} Z" fill="{col}" opacity="0.13"/>')
        if ray.get("extend_tangent") and abs(math.cos(rad)) > 0.15:
            wx = cx + R
            ty = cy - R * math.tan(rad)
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{wx}" y2="{ty:.1f}" stroke="{col}" stroke-width="3.8"/>')
            parts.append(f'<line x1="{wx}" y1="{cy}" x2="{wx}" y2="{ty:.1f}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>')
            parts.append(_dot(wx, ty, col, 9))
        elif abs(deg % 360 - 90) < 0.5 and ray.get("shoot_up"):
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="48" stroke="{col}" stroke-width="11" opacity="0.16"/>')
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="44" stroke="{col}" stroke-width="4.5" marker-end="url(#arrRed)"/>')
        else:
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{col}" stroke-width="4"/>')

        if ray.get("drop_proj"):
            parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{cy}" stroke="{PALETTE["red"]}" stroke-width="3" stroke-dasharray="5 4"/>')
            parts.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{cy}" stroke="{PALETTE["green"]}" stroke-width="4"/>')

        parts.append(_dot(px, py, col, 9.5, hollow=ray.get("hollow", False)))
        if ray.get("label"):
            lx = cx + (R + 36) * math.cos(rad)
            ly = cy - (R + 34) * math.sin(rad)
            anc = "start" if math.cos(rad) >= 0.25 else ("end" if math.cos(rad) <= -0.25 else "middle")
            parts.append(_halo_text(lx, ly + 6, ray["label"], 21, col, 700, anc))

    parts.append(_dot(cx, cy, PALETTE["ink"], 5.5))
    for pl in (pills or []):
        parts.append(_pill(pl["x"], pl["y"], pl["title"], pl.get("sub", ""), pl.get("color", PALETTE["blue"]), pl.get("bg", "#FFFFFF"), pl.get("bd", "#BFDBFE"), pl.get("w", 300)))

    return _svg_wrap("\n".join(parts), 880, 560)


# ---------------------------------------------------------------------------
# 3. SEQUENCES / STAIRCASE / BAR / COMPARISON PLOTS
# ---------------------------------------------------------------------------

def draw_sequence_plot(
    series: List[Dict],
    title_top: str = "",
    arch: Optional[Tuple[int, int, int, str]] = None,
    pills: Optional[List[Dict]] = None,
) -> str:
    px0, px1, py0, py1 = 100, 780, 85, 435
    all_x = [pt[0] for s in series for pt in s["points"]]
    all_y = [pt[1] for s in series for pt in s["points"]]
    xmin, xmax = min(all_x) - 0.5, max(all_x) + 0.5
    ymin, ymax = min(0, min(all_y) - 4), max(all_y) + 6

    def mx(x): return px0 + (x - xmin) / (xmax - xmin) * (px1 - px0)
    def my(y): return py1 - (y - ymin) / (ymax - ymin) * (py1 - py0)

    parts = []
    if title_top:
        parts.append(_halo_text(440, 42, title_top, 22, PALETTE["sub"], 600, "middle"))
    parts.append(f'<line x1="{px0}" y1="{my(0):.1f}" x2="{px1}" y2="{my(0):.1f}" stroke="{PALETTE["axis"]}" stroke-width="2.2"/>')

    for idx, s in enumerate(series):
        col = s.get("color", PALETTE["blue"])
        dashed = ' stroke-dasharray="9 7"' if s.get("dashed") else ""
        pts = " ".join(f"{mx(pt[0]):.1f},{my(pt[1]):.1f}" for pt in s["points"])
        parts.append(f'<polyline fill="none" stroke="{col}" stroke-width="4.5"{dashed} points="{pts}"/>')
        for x, y, *rest in [(*pt, None) if len(pt) == 2 else pt for pt in s["points"]]:
            sx, sy = mx(x), my(y)
            parts.append(_dot(sx, sy, col, 10))
            lbl_val = rest[0] if rest[0] is not None else f"{y:g}"
            parts.append(_halo_text(sx, sy - 18 if y >= 0 else sy + 28, lbl_val, 20, col, 700, "middle"))
            parts.append(_halo_text(sx, py1 + 68, f"n={x}", 19, PALETTE["sub"], 600, "middle"))
        if s.get("label"):
            l_idx = s.get("label_idx", -1 if len(series) == 1 else (max(0, len(s["points"]) // 2 - (idx % 2))))
            lx, ly = s["points"][l_idx][:2]
            dy_lbl = s.get("label_dy", -42 if ly >= 0 else 58)
            parts.append(_halo_text(mx(lx), my(ly) + dy_lbl, s["label"], 21, col, 700, "middle"))

    if arch:
        n1, n_mid, n2, txt = arch
        x1, x2, xm = mx(n1), mx(n2), mx(n_mid)
        parts.append(f'<path d="M {x1:.1f} 145 Q {xm:.1f} 65 {x2:.1f} 145" fill="none" stroke="{PALETTE["red"]}" stroke-width="3.5" stroke-dasharray="6 5"/>')
        parts.append(_halo_text(xm, 88, txt, 22, PALETTE["red"], 700, "middle"))

    for pl in (pills or []):
        parts.append(_pill(pl["x"], pl["y"], pl["title"], pl.get("sub", ""), pl.get("color", PALETTE["blue"]), "#FFFFFF", pl.get("bd", "#BFDBFE"), pl.get("w", 280)))
    return _svg_wrap("\n".join(parts), 880, 560)


# ---------------------------------------------------------------------------
# 4. INTERVALS / NUMBER LINE / SIGN TABLES
# ---------------------------------------------------------------------------

def draw_interval_tracks(tracks: List[Dict], center_pill: str = "", sign_zones: Optional[List[Dict]] = None) -> str:
    x0, x1 = 115, 765
    parts = []
    n = len(tracks)
    ys = [240] if n == 1 else ([140, 385] if n == 2 else [115, 265, 420])

    for tr, y in zip(tracks, ys):
        parts.append(_halo_text(x0, y - 48, tr.get("title", ""), 23, tr.get("title_color", PALETTE["ink"]), 700, "start"))
        parts.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{PALETTE["axis"]}" stroke-width="3" marker-end="url(#arrAxis)"/>')
        vmin, vmax = tr.get("range", (-5, 10))
        def mx(v): return x0 + 35 + (v - vmin) / (vmax - vmin) * (x1 - x0 - 70)

        for seg in tr.get("segments", []):
            sa, sb = mx(seg["a"]), mx(seg["b"])
            col = seg.get("color", PALETTE["blue"])
            parts.append(f'<line x1="{sa:.1f}" y1="{y}" x2="{sb:.1f}" y2="{y}" stroke="{col}" stroke-width="14" stroke-linecap="round" opacity="0.22"/>')
            parts.append(f'<line x1="{sa:.1f}" y1="{y}" x2="{sb:.1f}" y2="{y}" stroke="{col}" stroke-width="6" stroke-linecap="round"/>')
            parts.append(_dot(sa, y, col, 10, hollow=not seg.get("closed_a", True)))
            parts.append(_dot(sb, y, col, 10, hollow=not seg.get("closed_b", True)))

        for mk in tr.get("marks", []):
            sx = mx(mk["val"])
            col = mk.get("color", PALETTE["ink"])
            if mk.get("cut"):
                parts.append(f'<line x1="{sx:.1f}" y1="{y - 34}" x2="{sx:.1f}" y2="{y + 34}" stroke="{col}" stroke-width="3.5" stroke-dasharray="5 4"/>')
            parts.append(_dot(sx, y, col, mk.get("r", 9.5), hollow=mk.get("hollow", False)))
            parts.append(_halo_text(sx, y + 40, mk["label"], 21, col, 700, "middle"))
            if mk.get("top_label"):
                parts.append(_halo_text(sx, y - 24, mk["top_label"], 20, col, 700, "middle"))

    if center_pill:
        parts.append(f'<rect x="190" y="232" width="500" height="46" rx="23" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red_bd"]}" stroke-width="1.6"/>')
        parts.append(f'<text x="440" y="262" text-anchor="middle" font-size="21" font-weight="700" fill="{PALETTE["ink"]}">{center_pill}</text>')

    if sign_zones:
        # Render wavy +/- sign curve across the track
        y_base = ys[0]
        for z in sign_zones:
            zx0, zx1 = z["x0"], z["x1"]
            is_pos = z["sign"] == "+"
            col = PALETTE["green"] if is_pos else PALETTE["red"]
            cy = y_base - 46 if is_pos else y_base + 52
            xm = (zx0 + zx1) / 2
            parts.append(f'<rect x="{zx0 + 4:.1f}" y="{min(y_base, cy) - 24:.1f}" width="{zx1 - zx0 - 8:.1f}" height="68" rx="14" fill="{col}" opacity="0.10"/>')
            parts.append(f'<text x="{xm:.1f}" y="{cy + 8:.1f}" text-anchor="middle" font-size="34" font-weight="700" fill="{col}">{z["sign"]}</text>')

    return _svg_wrap("\n".join(parts), 880, 560)


# ---------------------------------------------------------------------------
# 5. GEOMETRY STUDIO (TRIANGLES, POLYGONS, CIRCLES, 3D SOLIDS)
# ---------------------------------------------------------------------------

def draw_geometry_svg(kind: str, cfg: Dict) -> str:
    parts = []
    if kind == "triangle":
        pts = cfg["pts"]  # [(x,y), (x,y), (x,y)]
        p_str = " ".join(f"{x},{y}" for x, y in pts)
        parts.append(f'<polygon points="{p_str}" fill="{cfg.get("fill", PALETTE["blue_soft"])}" stroke="{PALETTE["ink"]}" stroke-width="4" stroke-linejoin="round"/>')
        for hx, hy, col in cfg.get("right_angles", []):
            parts.append(f'<rect x="{hx}" y="{hy}" width="24" height="24" fill="none" stroke="{col}" stroke-width="2.8"/>')
        for seg in cfg.get("segments", []):
            parts.append(f'<line x1="{seg[0][0]}" y1="{seg[0][1]}" x2="{seg[1][0]}" y2="{seg[1][1]}" stroke="{seg[2]}" stroke-width="{seg[3]}" stroke-dasharray="{seg[4]}"/>')
        for vx, vy, lbl, dx, dy in cfg.get("vertices", []):
            parts.append(_dot(vx, vy, PALETTE["ink"], 6.5))
            parts.append(_halo_text(vx + dx, vy + dy, lbl, 24, PALETTE["ink"], 700, "middle"))
        for lx, ly, lbl, col in cfg.get("labels", []):
            parts.append(_halo_text(lx, ly, lbl, 22, col, 700, "middle"))

    elif kind == "polygon":
        n = cfg.get("sides", 6)
        cx, cy, R = 360 if cfg.get("pill") else 440, 280, 175
        pts = [(cx + R * math.cos(2 * math.pi * i / n - math.pi / 2), cy + R * math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
        p_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        parts.append(f'<polygon points="{p_str}" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="4.5" stroke-linejoin="round"/>')
        if cfg.get("wedges"):
            p0, p1 = pts[0], pts[1]
            parts.append(f'<polygon points="{cx},{cy} {p0[0]:.1f},{p0[1]:.1f} {p1[0]:.1f},{p1[1]:.1f}" fill="{PALETTE["red"]}" opacity="0.22" stroke="{PALETTE["red"]}" stroke-width="2.5"/>')
            parts.append(_dot(cx, cy, PALETTE["red"], 7))
        for seg in cfg.get("diagonals", []):
            a, b = pts[seg[0]], pts[seg[1]]
            parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{seg[2]}" stroke-width="3.5" stroke-dasharray="{seg[3]}"/>')
        for lx, ly, lbl, col in cfg.get("labels", []):
            parts.append(_halo_text(lx, ly, lbl, 23, col, 700, "middle"))
        if cfg.get("pill"):
            pl = cfg["pill"]
            parts.append(_pill(pl["x"], pl["y"], pl["title"], pl.get("sub", ""), pl.get("color", PALETTE["red"]), "#FFFFFF", PALETTE["red_bd"], pl.get("w", 280)))

    elif kind == "quad":
        pts = cfg["pts"]
        p_str = " ".join(f"{x},{y}" for x, y in pts)
        parts.append(f'<polygon points="{p_str}" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["ink"]}" stroke-width="4" stroke-linejoin="round"/>')
        for seg in cfg.get("segments", []):
            parts.append(f'<line x1="{seg[0][0]}" y1="{seg[0][1]}" x2="{seg[1][0]}" y2="{seg[1][1]}" stroke="{seg[2]}" stroke-width="{seg[3]}" stroke-dasharray="{seg[4]}"/>')
        for lx, ly, lbl, col in cfg.get("labels", []):
            parts.append(_halo_text(lx, ly, lbl, 23, col, 700, "middle"))

    elif kind == "circle":
        cx, cy, R = 370 if cfg.get("pill") else 440, 285, 168
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="rgba(37,99,235,0.06)" stroke="{PALETTE["ink"]}" stroke-width="3.8"/>')
        if cfg.get("sector_deg"):
            deg = cfg["sector_deg"]
            rad = math.radians(deg)
            px, py = cx + R * math.cos(rad), cy - R * math.sin(rad)
            parts.append(f'<path d="M {cx} {cy} L {cx + R} {cy} A {R} {R} 0 0 0 {px:.1f} {py:.1f} Z" fill="{PALETTE["red"]}" opacity="0.22" stroke="{PALETTE["red"]}" stroke-width="3"/>')
        for seg in cfg.get("lines", []):
            parts.append(f'<line x1="{seg[0][0]}" y1="{seg[0][1]}" x2="{seg[1][0]}" y2="{seg[1][1]}" stroke="{seg[2]}" stroke-width="3.5" stroke-dasharray="{seg[3]}"/>')
        for pt in cfg.get("dots", []):
            parts.append(_dot(pt[0], pt[1], pt[2], 8))
        for lx, ly, lbl, col in cfg.get("labels", []):
            parts.append(_halo_text(lx, ly, lbl, 22, col, 700, "middle"))
        if cfg.get("pill"):
            pl = cfg["pill"]
            parts.append(_pill(pl["x"], pl["y"], pl["title"], pl.get("sub", ""), pl.get("color", PALETTE["blue"]), "#FFFFFF", "#BFDBFE", pl.get("w", 280)))

    elif kind == "solid_cone_cyl":
        # Visual 1/3 cone inside cylinder comparison OR standalone cone/prism
        if cfg.get("mode") == "prism_diag":
            # Isometric box with glowing space diagonal
            f_pts = "250,210 530,210 530,430 250,430"
            b_pts = "340,120 620,120 620,340 340,340"
            parts.append(f'<polygon points="{b_pts}" fill="rgba(37,99,235,0.06)" stroke="{PALETTE["muted"]}" stroke-width="2.5" stroke-dasharray="7 5"/>')
            for (x1, y1), (x2, y2) in [((250,210),(340,120)), ((530,210),(620,120)), ((530,430),(620,340)), ((250,430),(340,340))]:
                parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{PALETTE["ink"]}" stroke-width="3"/>')
            parts.append(f'<polygon points="{f_pts}" fill="rgba(37,99,235,0.08)" stroke="{PALETTE["ink"]}" stroke-width="3.5"/>')
            # Surface diagonal & 3D space diagonal
            parts.append(f'<line x1="250" y1="430" x2="620" y2="340" stroke="{PALETTE["blue"]}" stroke-width="3" stroke-dasharray="6 5"/>')
            parts.append(f'<line x1="250" y1="430" x2="620" y2="120" stroke="{PALETTE["red"]}" stroke-width="5.5" filter="url(#glowCurve)"/>')
            parts.append(_dot(250, 430, PALETTE["red"], 9))
            parts.append(_dot(620, 120, PALETTE["red"], 9))
            parts.append(_halo_text(440, 250, "d = √(a² + b² + c²)", 25, PALETTE["red"], 700, "middle"))
            parts.append(_halo_text(390, 468, "a = 3 cm", 21, PALETTE["ink"], 700, "middle"))
            parts.append(_halo_text(605, 398, "b = 4 cm", 21, PALETTE["ink"], 700, "start"))
            parts.append(_halo_text(640, 235, "c = 12 cm", 21, PALETTE["ink"], 700, "start"))
        else:
            # Cylinder + Cone side by side: V_koni = 1/3 V_silindir
            # Cylinder at x=260
            parts.append(f'<rect x="170" y="130" width="180" height="290" fill="rgba(37,99,235,0.08)" stroke="none"/>')
            parts.append(f'<ellipse cx="260" cy="420" rx="90" ry="28" fill="rgba(37,99,235,0.16)" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
            parts.append(f'<line x1="170" y1="130" x2="170" y2="420" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
            parts.append(f'<line x1="350" y1="130" x2="350" y2="420" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
            parts.append(f'<ellipse cx="260" cy="130" rx="90" ry="28" fill="#EFF6FF" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
            parts.append(_halo_text(260, 495, "V = πr²h", 24, PALETTE["blue"], 700, "middle"))
            # Cone at x=610
            parts.append(f'<ellipse cx="610" cy="420" rx="90" ry="28" fill="rgba(225,29,72,0.18)" stroke="{PALETTE["red"]}" stroke-width="3.5"/>')
            parts.append(f'<polygon points="610,130 520,420 700,420" fill="rgba(225,29,72,0.12)" stroke="{PALETTE["red"]}" stroke-width="3.5" stroke-linejoin="round"/>')
            parts.append(f'<line x1="610" y1="130" x2="610" y2="420" stroke="{PALETTE["ink"]}" stroke-width="2.5" stroke-dasharray="6 5"/>')
            parts.append(f'<line x1="610" y1="420" x2="700" y2="420" stroke="{PALETTE["ink"]}" stroke-width="2.8"/>')
            parts.append(_halo_text(622, 290, "h", 22, PALETTE["ink"], 700, "start"))
            parts.append(_halo_text(655, 412, "r", 22, PALETTE["ink"], 700, "middle"))
            parts.append(_halo_text(610, 495, "V = ⅓ · πr²h", 24, PALETTE["red"], 700, "middle"))
            parts.append(_pill(380, 230, "Tam 1/3 Oranı", "Aynı taban & yükseklik", PALETTE["red"], "#FFFFFF", PALETTE["red_bd"], 220))

    return _svg_wrap("\n".join(parts), 880, 560)


# ---------------------------------------------------------------------------
# 6. SETS / VENN / FACTOR TREE / ALGEBRA TILES / FLOWCHART / DATA STATS
# ---------------------------------------------------------------------------

def draw_sets_shells() -> str:
    # Nested N c Z c Q c R plus disjoint Q'
    shells = [
        (320, 280, 240, 210, "#EFF6FF", PALETTE["blue"], "R  (Gerçek Sayılar)", 135, 118),
        (295, 290, 185, 160, "#ECFDF5", PALETTE["green"], "Q  (Rasyonel: a/b)", 162, 175),
        (280, 305, 130, 110, "#FFFBEB", PALETTE["amber"], "Z  (…−2, −1, 0, 1…)", 196, 235),
        (280, 320, 76, 60, "#FFFFFF", PALETTE["ink"], "N  (0, 1, 2…)", 280, 325),
    ]
    parts = []
    for cx, cy, rx, ry, fill, col, lbl, tx, ty in shells:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{col}" stroke-width="3.2"/>')
        anc = "middle" if tx == cx else "start"
        parts.append(_halo_text(tx, ty, lbl, 20, col, 700, anc))
    # Disjoint Q' irrational island inside R
    parts.append(f'<rect x="595" y="135" width="225" height="275" rx="28" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="3.2" stroke-dasharray="8 6"/>')
    parts.append(_halo_text(707, 195, "Q'  (İrrasyonel)", 22, PALETTE["red"], 700, "middle"))
    parts.append(_halo_text(707, 255, "π ≈ 3,14159…", 22, PALETTE["ink"], 700, "middle"))
    parts.append(_halo_text(707, 300, "√2 ≈ 1,41421…", 22, PALETTE["ink"], 700, "middle"))
    parts.append(_halo_text(707, 345, "e ≈ 2,71828…", 22, PALETTE["ink"], 700, "middle"))
    return _svg_wrap("\n".join(parts), 880, 560)


def draw_algebra_tiles(mode: str = "diff_squares") -> str:
    if mode == "diff_squares":
        # Geometric visual proof of a^2 - b^2 = (a - b)(a + b)
        parts = [
            f'<rect x="110" y="95" width="290" height="290" rx="10" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>',
            f'<rect x="290" y="95" width="110" height="110" rx="8" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="3" stroke-dasharray="6 5"/>',
            _halo_text(200, 250, "a² − b²", 32, PALETTE["blue"], 700, "middle"),
            _halo_text(345, 158, "− b²", 24, PALETTE["red"], 700, "middle"),
            _halo_text(255, 420, "a", 24, PALETTE["ink"], 700, "middle"),
            f'<line x1="430" y1="240" x2="495" y2="240" stroke="{PALETTE["ink"]}" stroke-width="4" marker-end="url(#arrInk)"/>',
            f'<rect x="520" y="155" width="280" height="170" rx="12" fill="{PALETTE["green_soft"]}" stroke="{PALETTE["green"]}" stroke-width="3.5"/>',
            _halo_text(660, 248, "(a − b)(a + b)", 26, PALETTE["green"], 700, "middle"),
            _halo_text(660, 138, "a + b", 23, PALETTE["ink"], 700, "middle"),
            _halo_text(828, 246, "a − b", 23, PALETTE["ink"], 700, "start"),
        ]
        return _svg_wrap("\n".join(parts), 880, 560)
    # Binomial square (x - y)^2 vs x^2 + y^2 trap
    parts = [
        f'<rect x="140" y="80" width="320" height="320" rx="12" fill="none" stroke="{PALETTE["ink"]}" stroke-width="3.5"/>',
        f'<rect x="140" y="80" width="210" height="210" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="2.5"/>',
        f'<rect x="350" y="290" width="110" height="110" fill="{PALETTE["green_soft"]}" stroke="{PALETTE["green"]}" stroke-width="2.5"/>',
        f'<rect x="350" y="80" width="110" height="210" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="2.5"/>',
        f'<rect x="140" y="290" width="210" height="110" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="2.5"/>',
        _halo_text(245, 192, "x²", 32, PALETTE["blue"], 700, "middle"),
        _halo_text(405, 352, "y²", 28, PALETTE["green"], 700, "middle"),
        _halo_text(405, 192, "x·y", 24, PALETTE["red"], 700, "middle"),
        _halo_text(245, 352, "x·y", 24, PALETTE["red"], 700, "middle"),
        _pill(505, 165, "Ortadaki 2xy Unutulmaz!", "x² + y² = (x−y)² + 2xy", PALETTE["red"], "#FFFFFF", PALETTE["red_bd"], 320),
    ]
    return _svg_wrap("\n".join(parts), 880, 560)


def draw_factor_or_power(mode: str = "powers", title_top: str = "") -> str:
    parts = []
    if title_top:
        parts.append(_halo_text(440, 44, title_top, 22, PALETTE["sub"], 600, "middle"))
    if mode == "powers":
        # Negative exponent symmetry bridge: 2^3=8 -> 2^0=1 -> 2^-1=1/2 -> 2^-3=1/8
        xs = [125, 250, 375, 500, 625, 750]
        labels = [("2³", "8", PALETTE["blue"]), ("2²", "4", PALETTE["blue"]), ("2¹", "2", PALETTE["blue"]),
                  ("2⁰", "1", PALETTE["amber"]), ("2⁻¹", "½", PALETTE["red"]), ("2⁻³", "⅛", PALETTE["red"])]
        parts.append(f'<line x1="95" y1="280" x2="785" y2="280" stroke="{PALETTE["axis"]}" stroke-width="3"/>')
        for x, (pw, val, col) in zip(xs, labels):
            parts.append(f'<rect x="{x - 42}" y="190" width="84" height="62" rx="16" fill="{col}" opacity="0.12" stroke="{col}" stroke-width="2.5"/>')
            parts.append(_halo_text(x, 229, pw, 25, col, 700, "middle"))
            parts.append(_halo_text(x, 330, val, 26, PALETTE["ink"], 700, "middle"))
        parts.append(_pill(200, 395, "Eksi Üs Sayıyı Negatif Yapmaz!", "Sadece 1 / aⁿ olarak ters çevirir", PALETTE["red"], "#FFFFFF", PALETTE["red_bd"], 480))
    elif mode == "radical":
        # Fractional exponent visual bridge: a^(m/n) <-> n-th root of a^m
        parts.append(f'<rect x="95" y="135" width="300" height="220" rx="26" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3"/>')
        parts.append(_halo_text(245, 255, "ⁿ√(aᵐ)", 46, PALETTE["blue"], 700, "middle"))
        parts.append(_halo_text(245, 325, "Kök derecesi n paydaya", 19, PALETTE["sub"], 600, "middle"))
        parts.append(f'<line x1="415" y1="245" x2="465" y2="245" stroke="{PALETTE["ink"]}" stroke-width="4.5" marker-end="url(#arrInk)"/>')
        parts.append(f'<rect x="485" y="135" width="300" height="220" rx="26" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="3"/>')
        parts.append(_halo_text(635, 255, "a^(m/n)", 44, PALETTE["red"], 700, "middle"))
        parts.append(_halo_text(635, 325, "Çift kökte |a| mutlak değer!", 19, PALETTE["red"], 700, "middle"))
    else:
        # Factor tree / EBOB-EKOK Venn factors
        parts.append(f'<circle cx="345" cy="275" r="155" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
        parts.append(f'<circle cx="535" cy="275" r="155" fill="rgba(225,29,72,0.10)" stroke="{PALETTE["red"]}" stroke-width="3.5"/>')
        parts.append(_halo_text(255, 275, "Sadece a", 22, PALETTE["blue"], 700, "middle"))
        parts.append(_halo_text(440, 260, "EBOB", 26, PALETTE["ink"], 700, "middle"))
        parts.append(_halo_text(440, 295, "(Ortak)", 19, PALETTE["sub"], 600, "middle"))
        parts.append(_halo_text(625, 275, "Sadece b", 22, PALETTE["red"], 700, "middle"))
        parts.append(_halo_text(440, 480, "EBOB(a,b) × EKOK(a,b) = a × b", 25, PALETTE["ink"], 700, "middle"))
    return _svg_wrap("\n".join(parts), 880, 560)


def draw_flow_or_counting(mode: str = "flow", title_top: str = "") -> str:
    parts = []
    if mode == "flow":
        nodes = [
            (440, 88, 220, 66, "Başla: n=1, S=1", PALETTE["ink"], "#FFFFFF"),
            (440, 230, 250, 74, "Koşul: n < 4 mü?", PALETTE["amber"], PALETTE["amber_soft"]),
            (230, 395, 240, 72, "n ← n+1,  S ← S·n", PALETTE["blue"], PALETTE["blue_soft"]),
            (660, 395, 220, 72, "Çıktı: S Yazdır", PALETTE["green"], PALETTE["green_soft"]),
        ]
        parts.append(f'<line x1="440" y1="121" x2="440" y2="188" stroke="{PALETTE["ink"]}" stroke-width="3.5" marker-end="url(#arrInk)"/>')
        parts.append(f'<path d="M 355 267 L 230 267 L 230 354" fill="none" stroke="{PALETTE["blue"]}" stroke-width="3.5" marker-end="url(#arrBlue)"/>')
        parts.append(_halo_text(275, 252, "EVET", 19, PALETTE["blue"], 700, "middle"))
        parts.append(f'<path d="M 525 267 L 660 267 L 660 354" fill="none" stroke="{PALETTE["green"]}" stroke-width="3.5" marker-end="url(#arrGreen)"/>')
        parts.append(_halo_text(605, 252, "HAYIR", 19, PALETTE["green"], 700, "middle"))
        parts.append(f'<path d="M 110 395 L 70 395 L 70 230 L 310 230" fill="none" stroke="{PALETTE["blue"]}" stroke-width="3" stroke-dasharray="6 5" marker-end="url(#arrBlue)"/>')
        for cx, cy, w, h, lbl, col, bg in nodes:
            parts.append(f'<rect x="{cx - w/2}" y="{cy - h/2}" width="{w}" height="{h}" rx="18" fill="{bg}" stroke="{col}" stroke-width="3"/>')
            parts.append(_halo_text(cx, cy + 8, lbl, 21, PALETTE["ink"], 700, "middle"))
    else:
        # Permutation vs Combination visual contrast
        parts.append(f'<rect x="75" y="105" width="340" height="350" rx="28" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3"/>')
        parts.append(_halo_text(245, 160, "PERMÜTASYON P(n,r)", 22, PALETTE["blue"], 700, "middle"))
        parts.append(_halo_text(245, 200, "Sıralama ÖNEMLİ!", 20, PALETTE["ink"], 700, "middle"))
        parts.append(_pill(115, 235, "AB ≠ BA", "Başkan + Yardımcı farklı", PALETTE["blue"], "#FFFFFF", "#BFDBFE", 260))
        parts.append(_halo_text(245, 395, "n! / (n − r)!", 30, PALETTE["blue"], 700, "middle"))

        parts.append(f'<rect x="465" y="105" width="340" height="350" rx="28" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="3"/>')
        parts.append(_halo_text(635, 160, "KOMBİNASYON C(n,r)", 22, PALETTE["red"], 700, "middle"))
        parts.append(_halo_text(635, 200, "Sadece SEÇİM!", 20, PALETTE["ink"], 700, "middle"))
        parts.append(_pill(505, 235, "{A, B} = {B, A}", "Aynı 2 kişilik ekip", PALETTE["red"], "#FFFFFF", PALETTE["red_bd"], 260))
        parts.append(_halo_text(635, 395, "n! / (r!(n − r)!)", 30, PALETTE["red"], 700, "middle"))
    return _svg_wrap("\n".join(parts), 880, 560)


def draw_data_stats(mode: str = "scatter") -> str:
    parts = []
    if mode == "scatter":
        # Strong negative vs near-zero scatter plots side by side
        for idx, (ox, r_lbl, pts, col, desc) in enumerate([
            (95, "r = −0,89 (Çok Güçlü)", [(30,20),(55,48),(85,78),(120,110),(155,142),(195,180),(230,215)], PALETTE["red"], "Mutlak değeri 1'e yakın!"),
            (475, "r = +0,42 (Zayıf)", [(30,190),(70,110),(110,165),(145,75),(185,120),(225,55),(255,95)], PALETTE["blue"], "Noktalar dağınık"),
        ]):
            parts.append(f'<rect x="{ox}" y="95" width="310" height="330" rx="22" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="2"/>')
            parts.append(_halo_text(ox + 155, 70, r_lbl, 22, col, 700, "middle"))
            parts.append(f'<line x1="{ox + 30}" y1="380" x2="{ox + 280}" y2="380" stroke="{PALETTE["axis"]}" stroke-width="2"/>')
            parts.append(f'<line x1="{ox + 30}" y1="380" x2="{ox + 30}" y2="125" stroke="{PALETTE["axis"]}" stroke-width="2"/>')
            parts.append(f'<line x1="{ox + pts[0][0]}" y1="{135 + pts[0][1]}" x2="{ox + pts[-1][0]}" y2="{135 + pts[-1][1]}" stroke="{col}" stroke-width="3" stroke-dasharray="7 5" opacity="0.65"/>')
            for dx, dy in pts:
                parts.append(_dot(ox + dx, 135 + dy, col, 7.5))
            parts.append(_halo_text(ox + 155, 455, desc, 20, PALETTE["sub"], 600, "middle"))
    elif mode == "boxplot":
        # Visual sorted strip {4, 6, 8, 8, 9, 13, 15} highlighting Q1=6, Q2=8, Q3=13
        vals = [4, 6, 8, 8, 9, 13, 15]
        xs = [120, 225, 330, 440, 550, 655, 760]
        parts.append(f'<rect x="200" y="180" width="480" height="110" rx="18" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3.5"/>')
        parts.append(f'<line x1="440" y1="180" x2="440" y2="290" stroke="{PALETTE["red"]}" stroke-width="5"/>')
        for x, v in zip(xs, vals):
            col = PALETTE["red"] if v in (6, 8, 13) and x in (225, 440, 655) else PALETTE["blue"]
            parts.append(_dot(x, 345, col, 11))
            parts.append(_halo_text(x, 392, str(v), 24, PALETTE["ink"], 700, "middle"))
        parts.append(_halo_text(225, 152, "Q₁ (Alt Çeyrek)", 21, PALETTE["blue"], 700, "middle"))
        parts.append(_halo_text(440, 152, "Q₂ (Ortanca)", 22, PALETTE["red"], 700, "middle"))
        parts.append(_halo_text(655, 152, "Q₃ (Üst Çeyrek)", 21, PALETTE["blue"], 700, "middle"))
    else:
        # Probability Venn / percentage loop
        parts.append(f'<rect x="120" y="175" width="180" height="120" rx="22" fill="{PALETTE["blue_soft"]}" stroke="{PALETTE["blue"]}" stroke-width="3"/>')
        parts.append(_halo_text(210, 245, "200 TL", 28, PALETTE["blue"], 700, "middle"))
        parts.append(f'<path d="M 305 215 Q 440 120 575 215" fill="none" stroke="{PALETTE["green"]}" stroke-width="4" marker-end="url(#arrGreen)"/>')
        parts.append(_halo_text(440, 148, "+%25 Artış (×1,25)", 22, PALETTE["green"], 700, "middle"))
        parts.append(f'<rect x="580" y="175" width="180" height="120" rx="22" fill="{PALETTE["red_soft"]}" stroke="{PALETTE["red"]}" stroke-width="3"/>')
        parts.append(_halo_text(670, 245, "250 TL", 28, PALETTE["red"], 700, "middle"))
        parts.append(f'<path d="M 575 265 Q 440 365 305 265" fill="none" stroke="{PALETTE["red"]}" stroke-width="4" marker-end="url(#arrRed)"/>')
        parts.append(_halo_text(440, 365, "−%20 İndirim (×0,80)", 22, PALETTE["red"], 700, "middle"))
        parts.append(_pill(230, 420, "Taban Değişir!", "+%25 ardından −%20 başa döndürür", PALETTE["ink"], "#FFFFFF", "#CBD5E1", 420))
    return _svg_wrap("\n".join(parts), 880, 560)


# ---------------------------------------------------------------------------
# MASTER DISPATCHER FOR ALL 84 CURRICULUM POSTS (#1 .. #84)
# ---------------------------------------------------------------------------

def render_svg_for_post(post_num: int, slide_role: str) -> str:
    """Return bespoke high-craft Studio SVG for post_num (1..84) and slide_role (cover|logic|trap|challenge)."""
    p = PALETTE

    # ---- SPECIFIC HIGH-SIGNAL BESPOKE VISUALIZATIONS + FAMILY ROUTING ----
    if post_num == 11:  # tan x & cot x
        if slide_role == "cover":
            return draw_unit_circle(
                rays=[
                    {"deg": 52, "color": p["blue"], "wedge": True, "extend_tangent": True, "label": "52°"},
                    {"deg": 90, "color": p["red"], "shoot_up": True, "label": ""},
                ],
                show_tangent_wall=True,
                pills=[
                    {"x": 510, "y": 58, "title": "90° → Kesişme YOK", "sub": "cos 90°=0 → paralel kaçar (+∞)", "color": p["red"], "bd": p["red_bd"], "w": 325},
                    {"x": 520, "y": 215, "title": "tan 52° ≈ 1,28", "sub": "Duvarı kesti → değer sonlu", "color": p["blue"], "bd": "#BFDBFE", "w": 300},
                ],
            )
        if slide_role == "logic":
            return draw_function_plot(
                curves=[{"fn": lambda x: math.tan(x), "color": p["blue"], "fill": True}],
                x_range=(-0.68 * math.pi, 1.68 * math.pi),
                y_range=(-3.8, 3.8),
                v_asym=[(-0.5 * math.pi, "−π/2"), (0.5 * math.pi, "π/2"), (1.5 * math.pi, "3π/2")],
                points=[{"x": 0.0, "y": 0.0, "color": p["blue"], "label": "0", "dy": 28},
                        {"x": math.pi, "y": 0.0, "color": p["blue"], "label": "π", "dy": 28}],
                labels=[{"x": -0.22 * math.pi, "y": 1.4, "text": "y = tan x", "color": p["blue"], "size": 25}],
                pills=[{"x": 515, "y": 52, "title": "Düşey Asimptot", "sub": "Eğri yaklaşır, asla değmez", "color": p["red"], "bd": p["red_bd"], "w": 245}],
            )
        if slide_role == "trap":
            return draw_interval_tracks(
                tracks=[
                    {"title": "f(x) = tan(x)  ·  (0, π) aralığı", "title_color": p["sub"], "range": (0, 4),
                     "segments": [{"a": 0, "b": 4, "closed_a": False, "closed_b": False, "color": p["blue"]}],
                     "marks": [{"val": 0, "label": "0", "hollow": True}, {"val": 2, "label": "π/2 (1 kopma)", "color": p["red"], "cut": True}, {"val": 4, "label": "π", "hollow": True}]},
                    {"title": "f(x) = tan(2x)  ·  (0, π) aralığı", "title_color": p["ink"], "range": (0, 4),
                     "segments": [{"a": 0, "b": 4, "closed_a": False, "closed_b": False, "color": p["blue"]}],
                     "marks": [{"val": 0, "label": "0", "hollow": True}, {"val": 1, "label": "π/4", "color": p["red"], "cut": True}, {"val": 3, "label": "3π/4", "color": p["red"], "cut": True}, {"val": 4, "label": "π", "hollow": True}]},
                ],
                center_pill="↓  Açı 2 kat hızlı → periyot yarıya iner  ↓",
            )
        return draw_unit_circle(
            rays=[{"deg": 0, "color": p["red"], "label": "0 (Dahil ●)"}, {"deg": 180, "color": p["red"], "label": "π (Dahil ●)"}],
            hline=True,
            top_note="cot x = cos x / sin x   →   sin x = 0 çizgisi (2π dahil değil ○)",
        )

    if post_num == 12:  # Geometrik Dizi
        if slide_role == "cover":
            return draw_sequence_plot(
                series=[
                    {"points": [(1, 3), (2, 6), (3, 12), (4, 24)], "color": p["blue"], "label": "r = +2 (Hep pozitif)", "label_idx": 2, "label_dy": -40},
                    {"points": [(1, -3), (2, 6), (3, -12), (4, 24)], "color": p["red"], "dashed": True, "label": "r = −2 (İşaret değişir!)", "label_idx": 2, "label_dy": 56},
                ],
                title_top="a₂ = 6 ve a₄ = 24 noktalarından İKİ farklı dizi geçer",
            )
        if slide_role == "logic":
            return draw_sequence_plot(
                series=[{"points": [(1, 2), (2, 4), (3, 8), (4, 16), (5, 32)], "color": p["blue"], "label": "aₙ = a₁ · rⁿ⁻¹"}],
                arch=(2, 3, 4, "a₂ · a₄ = a₃² (Simetri)"),
            )
        if slide_role == "trap":
            return draw_sequence_plot(
                series=[
                    {"points": [(2, 6), (3, 12), (4, 24)], "color": p["green"], "label": "+2 çarpanı", "label_idx": 1, "label_dy": -38},
                    {"points": [(2, 6), (3, -12), (4, 24)], "color": p["red"], "dashed": True, "label": "−2 tuzağı!", "label_idx": 1, "label_dy": 56},
                ],
                pills=[{"x": 96, "y": 54, "title": "r² = 4 ⇒ r = ±2", "sub": "Pozitif demediyse −2 de geçerli!", "color": p["red"], "bd": p["red_bd"], "w": 310}],
            )
        return draw_sequence_plot(
            series=[{"points": [(3, 4, "a₃"), (5, 8, "a₅ = ?"), (7, 16, "a₇")], "color": p["blue"]}],
            arch=(3, 5, 7, "a₃ · a₇ = a₅² = 64  (aₙ > 0)"),
        )

    if post_num == 18:  # Parabol
        if slide_role == "cover":
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: x * x, "color": p["muted"], "dashed": True},
                    {"fn": lambda x: (x - 3) ** 2 + 2, "color": p["blue"], "fill": True},
                ],
                x_range=(-2.5, 6.3), y_range=(-0.8, 9.5),
                arrows=[
                    {"from": (0, 0), "to": (3, 0), "color": p["amber"], "label": "+3 sağa", "dy": 30},
                    {"from": (3, 0), "to": (3, 2), "color": p["amber"], "label": "+2 yukarı", "dy": 0},
                ],
                points=[{"x": 3, "y": 2, "color": p["red"], "label": "T(3, 2)", "dx": 16, "dy": 6}],
                labels=[{"x": -1.7, "y": 4.8, "text": "y = x²", "color": p["sub"]},
                        {"x": 3.0, "y": 8.6, "text": "y = (x−3)² + 2", "color": p["blue"]}],
            )
        if slide_role == "logic":
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: 2.2 * x * x, "color": p["red"]},
                    {"fn": lambda x: 0.45 * x * x, "color": p["blue"]},
                    {"fn": lambda x: -0.7 * x * x, "color": p["green"], "dashed": True},
                ],
                x_range=(-3.4, 3.4), y_range=(-4.0, 5.2),
                labels=[{"x": 0.0, "y": 4.6, "text": "y = 2x² (Dar)", "color": p["red"]},
                        {"x": 2.4, "y": 2.2, "text": "y = ½x² (Geniş)", "color": p["blue"], "anchor": "end"},
                        {"x": 2.4, "y": -2.2, "text": "a < 0 (Aşağı)", "color": p["green"], "anchor": "end"}],
            )
        if slide_role == "trap":
            return draw_function_plot(
                curves=[{"fn": lambda x: (x - 3) ** 2 + 2, "color": p["blue"], "fill": True}],
                x_range=(-0.5, 6.5), y_range=(0, 10),
                v_asym=[(3.0, "x = 3")],
                points=[{"x": 3, "y": 2, "color": p["red"], "label": "T(3, 2) min", "dx": 14, "dy": -8}],
                pills=[{"x": 490, "y": 72, "title": "(x − 3)² + 2", "sub": "En küçük değer x=3'te → 2", "color": p["blue"], "w": 270}],
            )
        return draw_function_plot(
            curves=[{"fn": lambda x: -2 * x * x + 8 * x + 3, "color": p["red"], "fill": True}],
            x_range=(-1.5, 5.5), y_range=(-2, 13),
            points=[{"x": 2, "y": 11, "color": p["red"], "label": "Tepe (2, 11) max", "dx": 14, "dy": -10}],
            labels=[{"x": 2, "y": 4.5, "text": "a < 0 → En Büyük Değer", "color": p["ink"], "size": 21}],
        )

    # ---- GROUPED FAMILY DISPATCHER ACROSS REMAINING 81 POSTS ----
    # Unit circle & trig equations (#3, #7, #15, #23, #54)
    if post_num in (3, 7, 15, 23, 54):
        if post_num == 3:
            rays = [{"deg": 40, "color": p["blue"], "wedge": True, "label": "Esas: 40° (320°−360°)" if slide_role != "challenge" else "10°?"}]
            if slide_role == "trap":
                rays = [{"deg": 70, "color": p["muted"], "label": "70° (Yanlış!)"}, {"deg": 290, "color": p["green"], "wedge": True, "label": "290° (Esas Ölçü ✓)"}]
            return draw_unit_circle(rays, top_note="Negatif açılarda 360° ekleyip [0°, 360°) içine taşı")
        if post_num == 7:
            return draw_unit_circle(
                rays=[{"deg": 217, "color": p["red"], "drop_proj": True, "label": "III. Bölge (sin−, cos−)"}],
                show_quadrants=(slide_role in ("cover", "logic")),
                pills=[{"x": 520, "y": 95, "title": "3−4−5 Üçgeni", "sub": "cos=−4/5 → sin işareti?", "color": p["red"], "bd": p["red_bd"], "w": 270}] if slide_role != "logic" else None,
            )
        if post_num == 15:
            return draw_unit_circle(
                rays=[{"deg": 35, "color": p["blue"], "label": "α"}, {"deg": 145, "color": p["red"], "label": "180°−α (sin+)"}, {"deg": 235, "color": p["amber"], "label": "270°−α (isim değişir)"}],
                show_quadrants=True,
                top_note="180°±α isim korur · 90°/270°±α isim değiştirir!",
            )
        if post_num == 23:
            return draw_unit_circle(
                rays=[{"deg": 30, "color": p["blue"], "label": "x₁"}, {"deg": 150, "color": p["blue"], "label": "x₂"},
                      {"deg": 210, "color": p["red"], "label": "x₃"}, {"deg": 330, "color": p["red"], "label": "x₄"}],
                top_note="cos(2x) = 1/2  →  [0, 2π) aralığında kaç kök?",
            )
        return draw_unit_circle(
            rays=[{"deg": 38, "color": p["blue"], "drop_proj": True, "wedge": True, "label": "cos²x + sin²x = 1"}],
            pills=[{"x": 520, "y": 140, "title": "Pisagor Özdeşliği", "sub": "1 − cos²x = sin²x", "color": p["blue"], "w": 265}],
        )

    # Trig periodicity & wave (#19)
    if post_num == 19:
        scale = 1.0 if slide_role == "cover" else 2.0
        return draw_function_plot(
            curves=[
                {"fn": lambda x: math.cos(x), "color": p["muted"], "dashed": True},
                {"fn": lambda x, s=scale: math.cos(s * x) ** 2, "color": p["blue"], "fill": True},
            ],
            x_range=(0, 2 * math.pi), y_range=(-1.4, 1.5),
            v_asym=[(math.pi / scale, "Periyot T")],
            labels=[{"x": math.pi * 0.45, "y": 1.25, "text": "Kare olunca T yarıya düşer!", "color": p["red"]}],
        )

    # Sequences (#4, #8)
    if post_num in (4, 8):
        if post_num == 4:
            return draw_sequence_plot(
                series=[
                    {"points": [(1, 2), (2, 4), (3, 7), (4, 11)], "color": p["blue"], "label": "Artan dizi"},
                    {"points": [(1, 5), (2, 5), (3, 5), (4, 5)], "color": p["amber"], "dashed": True, "label": "Sabit dizi (k=? )"},
                ],
                title_top="n = 1, 2, 3, ... için terimlerin davranışı",
            )
        return draw_sequence_plot(
            series=[{"points": [(1, -1), (2, 3), (3, 7), (4, 11), (5, 15)], "color": p["blue"], "label": "+d = +4 sabit adım"}],
            arch=(2, 3, 4, "a₂ + a₄ = 2·a₃ (Aritmetik)"),
        )

    # Powers, Primes, Radicals, EBOB-EKOK, Modulo (#1, #2, #5, #6, #10)
    if post_num in (1, 2, 5, 6, 10):
        mode = "powers" if post_num == 1 else ("radical" if post_num == 5 else "ebob")
        return draw_factor_or_power(mode=mode, title_top=f"Görsel Yapı · #{post_num}")

    # Sets, Quantifiers, Logic, Probability (#13, #41, #45, #77, #78)
    if post_num in (13, 41, 45, 77, 78):
        if post_num == 13:
            return draw_sets_shells()
        if post_num in (41, 45):
            return draw_flow_or_counting("flow" if post_num == 41 else "perm")
        return draw_factor_or_power("ebob", "Olasılık Kümeleri: A, B ve Kesişim (A ∩ B)")

    # Algebra square identities & Polynomials (#17, #20)
    if post_num in (17, 20):
        return draw_algebra_tiles("binomial" if post_num == 17 and slide_role != "cover" else "diff_squares")

    # Intervals & Inequalities & Sign Tables & Log domains (#9, #24, #33, #35, #38, #43, #47)
    if post_num in (9, 24, 33, 35, 38, 43, 47):
        if post_num == 9:
            return draw_interval_tracks([
                {"title": "A = (−3, 4]", "title_color": p["blue"], "range": (-4, 9),
                 "segments": [{"a": -3, "b": 4, "closed_a": False, "closed_b": True, "color": p["blue"]}],
                 "marks": [{"val": -3, "label": "−3", "hollow": True}, {"val": 4, "label": "4"}]},
                {"title": "B = [1, 8)", "title_color": p["red"], "range": (-4, 9),
                 "segments": [{"a": 1, "b": 8, "closed_a": True, "closed_b": False, "color": p["red"]}],
                 "marks": [{"val": 1, "label": "1"}, {"val": 8, "label": "8", "hollow": True}]},
                {"title": "A ∩ B Ortak Bölge = [1, 4]", "title_color": p["green"], "range": (-4, 9),
                 "segments": [{"a": 1, "b": 4, "closed_a": True, "closed_b": True, "color": p["green"]}],
                 "marks": [{"val": 1, "label": "1 ●"}, {"val": 4, "label": "4 ●"}]},
            ])
        if post_num in (24, 38):
            return draw_interval_tracks(
                tracks=[{"title": "İşaret Tablosu & Payda Kökü Tuzağı", "range": (-4, 4),
                         "segments": [{"a": -2, "b": 0, "closed_a": True, "closed_b": False, "color": p["red"]}],
                         "marks": [{"val": -2, "label": "−2 ●", "color": p["green"]}, {"val": 0, "label": "0 ○ (Payda!)", "color": p["red"], "hollow": True, "cut": True}, {"val": 2, "label": "2 ●", "color": p["green"]}]}],
                sign_zones=[{"x0": 150, "x1": 280, "sign": "+"}, {"x0": 280, "x1": 440, "sign": "−"}, {"x0": 440, "x1": 600, "sign": "+"}, {"x0": 600, "x1": 730, "sign": "+"}],
            )
        return draw_interval_tracks([
            {"title": "Tanım / Eşitsizlik Güvenli Aralık", "title_color": p["blue"], "range": (-2, 8),
             "segments": [{"a": 1, "b": 7, "closed_a": False, "closed_b": False, "color": p["green"]}],
             "marks": [{"val": 1, "label": "Taban > 1", "hollow": True, "cut": True}, {"val": 2, "label": "x=2 (Yasak!)", "color": p["red"], "hollow": True}, {"val": 7, "label": "İç > 0", "hollow": True}]},
        ])

    # Function curves family (#14, #16, #21, #22, #25, #26, #27, #29, #30, #31, #34, #39, #51, #55)
    if post_num in (14, 16, 21, 22, 25, 26, 27, 29, 30, 31, 34, 39, 51, 55):
        if post_num == 14:
            return draw_function_plot(
                curves=[{"fn": lambda x: 0.4 * x * x, "color": p["blue"], "fill": True},
                        {"fn": lambda x: 0.15 * x ** 3, "color": p["red"], "dashed": True}],
                x_range=(-3.5, 3.5), y_range=(-4, 5),
                labels=[{"x": -2.2, "y": 2.8, "text": "Çift: y-ekseni simetrisi", "color": p["blue"]},
                        {"x": 2.0, "y": -2.4, "text": "Tek: Orijin simetrisi", "color": p["red"]}],
            )
        if post_num == 16:
            return draw_function_plot(
                curves=[{"fn": lambda x: 0.35 * (x + 2) * (x - 0.5) * (x - 2.5), "color": p["blue"], "fill": True}],
                x_range=(-3, 3.5), y_range=(-3.5, 4),
                points=[{"x": -2, "y": 0, "color": p["red"], "label": "Kök 1"}, {"x": 0.5, "y": 0, "color": p["red"], "label": "Kök 2"}, {"x": 2.5, "y": 0, "color": p["red"], "label": "Kök 3"}],
            )
        if post_num == 21:
            return draw_function_plot(
                curves=[{"fn": lambda x: x, "color": p["muted"], "dashed": True}, {"fn": lambda x: -2 * (x + 1) + 5, "color": p["blue"]}],
                x_range=(-2.5, 4.5), y_range=(-2, 6),
                points=[{"x": 0, "y": 3, "color": p["red"], "label": "(0, 3)"}, {"x": 1.5, "y": 0, "color": p["red"], "label": "(1.5, 0)"}],
            )
        if post_num == 22:
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: (x - 2) ** 2 - 1.5, "color": p["blue"]},
                    {"fn": lambda x: (x - 2) ** 2, "color": p["red"], "width": 6.5},
                    {"fn": lambda x: (x - 2) ** 2 + 1.5, "color": p["green"], "dashed": True},
                ],
                x_range=(-0.5, 4.5), y_range=(-2.2, 5.5),
                points=[{"x": 2, "y": 0, "color": p["red"], "label": "Δ = 0 (Teğet!)", "dy": 32, "anchor": "middle"}],
                labels=[{"x": 3.5, "y": 4.2, "text": "Δ < 0 (Kök yok)", "color": p["green"]}, {"x": 0.2, "y": 3.5, "text": "Δ > 0 (2 kök)", "color": p["blue"]}],
            )
        if post_num == 25:
            return draw_function_plot(
                curves=[{"fn": lambda x: 0.9 * x + 1, "color": p["green"]}, {"fn": lambda x: -1.1 * x + 2, "color": p["red"]}],
                x_range=(-3, 4), y_range=(-3, 5),
                labels=[{"x": 2.1, "y": 3.8, "text": "m > 0 (Artan)", "color": p["green"]}, {"x": 2.2, "y": -1.5, "text": "m < 0 (Azalan)", "color": p["red"]}],
            )
        if post_num == 26:
            return draw_function_plot(
                curves=[{"fn": lambda x: math.sqrt(max(0, x)), "domain": (0, 6), "color": p["blue"], "fill": True}],
                x_range=(-1, 6), y_range=(-0.6, 3.2),
                points=[{"x": 0, "y": 0, "color": p["red"], "label": "Başlangıç (İçi ≥ 0!)"}],
            )
        if post_num in (27, 31, 34, 39):
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: 2 ** x, "domain": (-2.5, 2.5), "color": p["blue"]},
                    {"fn": lambda x: math.log2(x) if x > 0.05 else None, "domain": (0.12, 5.5), "color": p["red"]},
                    {"fn": lambda x: x, "color": p["muted"], "dashed": True},
                ],
                x_range=(-2.5, 5.5), y_range=(-2.5, 5.5),
                points=[{"x": 0, "y": 1, "color": p["blue"], "label": "(0, 1)"}, {"x": 1, "y": 0, "color": p["red"], "label": "(1, 0)"}],
                labels=[{"x": 3.9, "y": 4.2, "text": "y = x Simetri", "color": p["sub"]}],
            )
        if post_num == 29:
            return draw_function_plot(
                curves=[{"fn": lambda x: -abs(2 * x - 6) + 8, "color": p["red"], "fill": True}],
                x_range=(-1, 7), y_range=(-1, 10),
                points=[{"x": 3, "y": 8, "color": p["red"], "label": "Sivri Tepe (3, 8)", "dy": -18, "anchor": "middle"}],
            )
        if post_num == 30:
            return draw_function_plot(
                curves=[{"fn": lambda x: 3 / (x - 2) + 5 if abs(x - 2) > 0.15 else None, "color": p["blue"]}],
                x_range=(-2, 6), y_range=(0, 10),
                v_asym=[(2.0, "x = 2")],
                h_asym=[(5.0, "y = 5 (Ulaşılmaz)")],
            )
        return draw_flow_or_counting("perm")

    # Calculus: Limits, Continuity, Derivatives & Optimization (#28, #32, #36, #40, #44, #48, #52, #56, #60, #64)
    if post_num in (28, 32, 36, 40, 44, 48, 52, 56, 60, 64):
        if post_num in (28, 36, 40):
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: 0.6 * x + 1, "domain": (-1, 2), "color": p["blue"]},
                    {"fn": lambda x: 0.6 * x + 2.4, "domain": (2, 5), "color": p["red"]},
                ],
                x_range=(-1, 5), y_range=(0, 6),
                points=[{"x": 2, "y": 2.2, "color": p["blue"], "hollow": True, "label": "Soldan Limit", "dx": -14, "anchor": "end"},
                        {"x": 2, "y": 3.6, "color": p["red"], "hollow": False, "label": "Sağdan Limit", "dx": 14}],
                v_asym=[(2.0, "x = 2")],
            )
        if post_num == 32:
            return draw_function_plot(
                curves=[{"fn": lambda x: 3 - 4 / (x + 1) if x > -0.2 else None, "domain": (0, 8), "color": p["blue"], "fill": True}],
                x_range=(0, 8), y_range=(0, 4.2),
                h_asym=[(3.0, "y = 3 (Yatay Asimptot, x → ∞)")],
            )
        if post_num in (44, 52, 56):
            # Parabola + glowing tangent slope line at x = 4
            return draw_function_plot(
                curves=[
                    {"fn": lambda x: 0.4 * x * x - 1.2 * x + 2.5, "color": p["blue"], "fill": True},
                    {"fn": lambda x: 1.2 * (x - 3) + 2.5, "domain": (1, 5), "color": p["red"], "width": 4.5},
                ],
                x_range=(-0.5, 5.5), y_range=(0, 7.5),
                points=[{"x": 3, "y": 2.5, "color": p["red"], "label": "Teğet Eğimi = f'(x₀)"}],
            )
        if post_num == 48:
            return draw_function_plot(
                curves=[{"fn": lambda x: abs(x * x - 4), "color": p["red"], "fill": True}],
                x_range=(-3.4, 3.4), y_range=(-0.4, 6.2),
                points=[{"x": -2, "y": 0, "color": p["red"], "label": "Sivri Uç (Türevsiz)", "dx": -10, "dy": -20, "anchor": "end"},
                        {"x": 2, "y": 0, "color": p["red"], "label": "Sivri Uç", "dx": 10, "dy": -20}],
            )
        return draw_function_plot(
            curves=[{"fn": lambda x: 0.35 * (x ** 3 - 12 * x) + 4, "color": p["blue"], "fill": True}],
            x_range=(-3.5, 3.5), y_range=(-3.5, 11.5),
            points=[{"x": -2, "y": 9.6, "color": p["green"], "label": "Yerel Maks (f'=0)"},
                    {"x": 2, "y": -1.6, "color": p["red"], "label": "Yerel Min (f'=0)"}],
        )

    # Algorithms & Counting (#37, #42, #46, #82)
    if post_num in (37, 42, 46, 82):
        return draw_flow_or_counting("flow" if post_num in (37, 82) else "perm")

    # Triangles Geometry (#49, #50, #53, #58, #61, #62, #65, #69, #81)
    if post_num in (49, 50, 53, 58, 61, 62, 65, 69, 81):
        if post_num in (50, 69):  # Right triangle with altitude h^2 = p*k
            return draw_geometry_svg("triangle", {
                "pts": [(150, 420), (730, 420), (340, 120)],
                "right_angles": [(340, 396, p["red"])],
                "segments": [((340, 120), (340, 420), p["red"], 4, "7 5")],
                "vertices": [(150, 420, "B", -22, 24), (730, 420, "C", 22, 24), (340, 120, "A (90°)", 0, -20)],
                "labels": [(215, 255, "9", p["blue"]), (565, 255, "12", p["blue"]), (365, 285, "h", p["red"]), (440, 455, "Hipotenüs = 15 (Öklid h² = p·k)", p["ink"])],
            })
        return draw_geometry_svg("triangle", {
            "pts": [(165, 425), (715, 425), (370, 115)],
            "segments": [((370, 115), (440, 425), p["red"], 3.5, "7 5")],
            "vertices": [(165, 425, "B", -22, 22), (715, 425, "C", 22, 22), (370, 115, "A", 0, -20)],
            "labels": [(370, 180, "72°", p["red"]), (240, 395, "48°", p["blue"]), (615, 395, "60°", p["green"]),
                       (440, 472, "Büyük açının karşısında uzun kenar bulunur", p["sub"])],
        })

    # Quadrilaterals & Polygons (#59, #63, #67, #71, #75, #83)
    if post_num in (59, 63, 67, 71, 75, 83):
        if post_num in (75, 83):
            return draw_geometry_svg("polygon", {
                "sides": 8 if post_num == 75 else 6,
                "wedges": True,
                "diagonals": [(0, 2, p["green"], "7 5")],
                "pill": {"x": 570, "y": 185, "title": "Dış Açı = 360° / n", "sub": "Düzgün çokgen sırrı", "color": p["red"], "w": 270},
            })
        return draw_geometry_svg("quad", {
            "pts": [(260, 130), (620, 130), (740, 410), (140, 410)],
            "segments": [((200, 270), (680, 270), p["red"], 4.5, "none")],
            "labels": [(440, 108, "Üst Taban (c)", p["blue"]), (440, 250, "Orta Taban = (a + c) / 2", p["red"]), (440, 448, "Alt Taban (a)", p["blue"])],
        })

    # Coordinate plane & Transformations (#57, #66, #70)
    if post_num in (57, 66, 70):
        if post_num == 66:
            return draw_function_plot(
                curves=[{"fn": lambda x: 4 / 3 * (x - 1) - 4, "domain": (1, 7), "color": p["blue"]}],
                x_range=(-0.5, 8.5), y_range=(-5.5, 5.5),
                arrows=[{"from": (1, -4), "to": (7, -4), "color": p["green"], "marker": "arrGreen", "label": "Δx = 6", "dy": 28},
                        {"from": (7, -4), "to": (7, 4), "color": p["red"], "marker": "arrRed", "label": "Δy = 8"}],
                points=[{"x": 1, "y": -4, "color": p["blue"], "label": "A(1, −4)"}, {"x": 7, "y": 4, "color": p["red"], "label": "B(7, 4)"}],
            )
        if post_num == 70:
            return draw_function_plot(
                curves=[{"fn": lambda x: 2 / 3 * x + 1, "color": p["blue"]}, {"fn": lambda x: -3 / 2 * x + 1, "color": p["red"]}],
                x_range=(-4, 4), y_range=(-4, 5),
                points=[{"x": 0, "y": 1, "color": p["ink"], "label": "90° Dik (m₁·m₂ = −1)"}],
            )
        return draw_function_plot(
            curves=[], x_range=(-5.5, 5.5), y_range=(-5, 5),
            arrows=[{"from": (-4, 3), "to": (3, 4), "color": p["amber"], "label": "Saat yönü 90° dönüş"}],
            points=[{"x": -4, "y": 3, "color": p["blue"], "label": "B(−4, 3)"}, {"x": 3, "y": 4, "color": p["red"], "label": "B'(3, 4)"}],
            show_grid=True,
        )

    # Circles & Sectors (#68, #72)
    if post_num in (68, 72):
        return draw_geometry_svg("circle", {
            "sector_deg": 60 if post_num == 72 else 130,
            "pill": {"x": 575, "y": 210, "title": "Alan = (α/360°)·πr²" if post_num == 72 else "Teğet + Yay = 180°",
                     "sub": "Merkez açı 60° = 1/6 daire" if post_num == 72 else "m(APB) = 50° → Yay = 130°", "color": p["blue"], "w": 270},
        })

    # 3D Solids (#76, #84)
    if post_num in (76, 84):
        return draw_geometry_svg("solid_cone_cyl", {"mode": "prism_diag" if post_num == 84 else "cone"})

    # Data, Scatter, Stats, Percentage (#73, #74, #79, #80)
    if post_num in (73, 74, 79, 80):
        mode = "boxplot" if post_num == 73 else ("scatter" if post_num in (74, 79) else "percent")
        return draw_data_stats(mode)

    # Default safety net (should never trigger since 1..84 are all mapped above!)
    return draw_function_plot(curves=[{"fn": lambda x: x * x, "color": p["blue"], "fill": True}])
