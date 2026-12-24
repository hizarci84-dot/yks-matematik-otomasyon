import base64
import html as html_lib
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

from playwright.sync_api import sync_playwright

from engine.maarif_svg_diagrams import PALETTE, render_svg_for_post

BRAND_NAME = "MÜFİT HOCA İLE MATEMATİK"
BRAND_HANDLE = "@mufithocailematematik"


def _consume_group(text: str, pos: int) -> Tuple[str, int]:
    """Read a {...} group or single token starting at pos."""
    n = len(text)
    while pos < n and text[pos] == " ":
        pos += 1
    if pos >= n:
        return "", pos
    if text[pos] == "{":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i], i + 1
            i += 1
        return text[start:], n
    return text[pos], pos + 1


def _strip_latex_delimiters(expr: str) -> str:
    s = str(expr or "").strip()
    if s.startswith("$") and s.endswith("$") and len(s) >= 2:
        s = s[1:-1].strip()
    return s


def latex_to_html(expr: str) -> str:
    """Convert curriculum LaTeX strings cleanly into stacked HTML/CSS math without raw backslashes."""
    s = _strip_latex_delimiters(expr)
    if not s:
        return ""

    token_map = {
        "Leftrightarrow": "⇔",
        "Rightarrow": "⇒",
        "longrightarrow": "→",
        "leftarrow": "←",
        "to": "→",
        "notin": "∉",
        "in": "∈",
        "neq": "≠",
        "leq": "≤",
        "geq": "≥",
        "approx": "≈",
        "equiv": "≡",
        "infty": "∞",
        "emptyset": "∅",
        "forall": "∀",
        "exists": "∃",
        "cdots": "⋯",
        "dots": "…",
        "cdot": "·",
        "times": "×",
        "pm": "±",
        "circ": "∘",
        "deg": "°",
        "parallel": "∥",
        "perp": "⊥",
        "cong": "≅",
        "sim": "∼",
        "triangle": "△",
        "subset": "⊂",
        "setminus": "∖",
        "cap": "∩",
        "cup": "∪",
        "vee": "∨",
        "wedge": "∧",
        "mid": "|",
        "not": "¬",
        "Delta": "Δ",
        "alpha": "α",
        "theta": "θ",
        "pi": "π",
        "sum": "∑",
        "lim": "lim",
        "sin": "sin",
        "cos": "cos",
        "tan": "tan",
        "cot": "cot",
        "sec": "sec",
        "csc": "csc",
        "log": "log",
        "ln": "ln",
        "max": "maks",
        "min": "min",
        "qquad": "&emsp;",
        "quad": "&ensp;",
    }
    for src, dst in (
        (r"\left\{", "{"),
        (r"\right\}", "}"),
        (r"\left(", "("),
        (r"\right)", ")"),
        (r"\left[", "["),
        (r"\right]", "]"),
        (r"\left|", "|"),
        (r"\right|", "|"),
        (r"\left.", ""),
        (r"\right.", ""),
        (r"\,", "&thinsp;"),
        (r"\ ", " "),
    ):
        s = s.replace(src, dst)
    # Degree shorthand: 90^\circ -> 90°, while keeping standalone \circ for f ∘ g
    s = re.sub(r"\^\\circ(?![a-zA-Z])", "°", s)
    # Match full LaTeX command names so prefixes like \in never corrupt \infty
    s = re.sub(r"\\([a-zA-Z]+)(?![a-zA-Z])", lambda m: token_map.get(m.group(1), m.group(0)), s)

    def _convert(chunk: str) -> str:
        out = []
        i = 0
        n = len(chunk)
        while i < n:
            if chunk.startswith(r"\frac", i):
                num, i = _consume_group(chunk, i + 5)
                den, i = _consume_group(chunk, i)
                out.append(
                    f'<span class="frac"><span class="num">{_convert(num)}</span>'
                    f'<span class="den">{_convert(den)}</span></span>'
                )
            elif chunk.startswith(r"\binom", i):
                top, i = _consume_group(chunk, i + 6)
                bot, i = _consume_group(chunk, i)
                out.append(
                    f'<span class="binom"><span class="bp">(</span>'
                    f'<span class="frac nb"><span class="num">{_convert(top)}</span>'
                    f'<span class="den">{_convert(bot)}</span></span><span class="bp">)</span></span>'
                )
            elif chunk.startswith(r"\sqrt", i):
                inner, i = _consume_group(chunk, i + 5)
                out.append(f'<span class="sqrt">√<span class="rad">{_convert(inner)}</span></span>')
            elif chunk.startswith(r"\text", i) or chunk.startswith(r"\mathrm", i):
                cmd_len = 5 if chunk.startswith(r"\text", i) else 7
                inner, i = _consume_group(chunk, i + cmd_len)
                out.append(html_lib.escape(inner))
            elif chunk.startswith(r"\mathbb", i):
                inner, i = _consume_group(chunk, i + 7)
                bb = {"R": "ℝ", "Z": "ℤ", "N": "ℕ", "Q": "ℚ", "C": "ℂ"}.get(inner.strip(), inner)
                out.append(html_lib.escape(bb))
            elif chunk.startswith(r"\overline", i):
                inner, i = _consume_group(chunk, i + 9)
                out.append(f'<span class="obar">{_convert(inner)}</span>')
            elif chunk.startswith(r"\widehat", i):
                inner, i = _consume_group(chunk, i + 8)
                out.append(f"m({html_lib.escape(inner)})")
            elif chunk.startswith(r"\bar", i):
                inner, i = _consume_group(chunk, i + 4)
                out.append(f"{html_lib.escape(inner)}&#772;")
            elif chunk[i] == "^":
                sup, i = _consume_group(chunk, i + 1)
                out.append(f"<sup>{_convert(sup)}</sup>")
            elif chunk[i] == "_":
                sub, i = _consume_group(chunk, i + 1)
                out.append(f"<sub>{_convert(sub)}</sub>")
            elif chunk[i] == "{":
                inner, i = _consume_group(chunk, i)
                # Keep explicit set braces if escaped previously, otherwise unwrap group
                out.append(_convert(inner))
            elif chunk[i] == "\\":
                # Unknown backslash fallback: strip slash cleanly
                i += 1
            else:
                ch = chunk[i]
                if ch in ("<", ">"):
                    out.append(html_lib.escape(ch))
                else:
                    out.append(ch)
                i += 1
        return "".join(out)

    # Preserve set braces by matching `{` followed by elements and `,` only after `∈` or `=`
    s = re.sub(r"([∈=])\s*\{([^{}]+)\}", lambda m: f"{m.group(1)} &#123;{m.group(2)}&#125;", s)
    return _convert(s)


def prettify_prose(text: str) -> str:
    """Clean plain Turkish prose & option chips (<=, !=, ^2, _n, pi -> proper symbols)."""
    s = str(text or "").strip()
    s = s.replace("R\\{0}", "ℝ ∖ {0}").replace(" \\ ", " ∖ ")
    s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥").replace("<->", "↔").replace("->", "→").replace("<-", "←")
    s = re.sub(r"(?<![a-zA-Z])pi(?![a-zA-Z])", "π", s)
    sub_tbl = str.maketrans("0123456789+-()nkmpqrs", "₀₁₂₃₄₅₆₇₈₉₊₋₍₎ₙₖₘₚqᵣₛ")
    sup_tbl = str.maketrans("0123456789+-()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿ")
    s = re.sub(r"_\(([^()]+)\)", lambda m: m.group(1).translate(sub_tbl), s)
    s = re.sub(r"_([0-9kmn]+)", lambda m: m.group(1).translate(sub_tbl), s)
    s = re.sub(r"\^\(([^()]+)\)", lambda m: m.group(1).translate(sup_tbl), s)
    for src, dst in (("^2", "²"), ("^3", "³"), ("^4", "⁴"), ("^5", "⁵"), ("^6", "⁶")):
        s = s.replace(src, dst)
    return s


def concise_sentence(text: str, max_chars: int = 96) -> str:
    """Return a clean complete sentence fitting within max_chars instead of awkward mid-word chops."""
    s = prettify_prose(text)
    if len(s) <= max_chars:
        return s
    # Pick first sentence if cleanly punctuated
    first = re.split(r"(?<=[.!?])\s+", s)[0]
    if 18 <= len(first) <= max_chars + 12:
        return first
    return s[: max_chars - 3].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def split_question_and_options(prompt: str) -> Tuple[str, List[str]]:
    """Separate main question prose from trailing A) ... B) ... C) ... option tokens."""
    text = prettify_prose(prompt)
    parts = re.split(r"\s{2,}(?=[A-E]\)\s)", text)
    if len(parts) >= 2:
        q_stem = parts[0].strip()
        opts = [p.strip() for p in parts[1:] if p.strip()]
        return q_stem, opts

    # Single-space fallback: match A) .. before next B) ..
    m = re.search(r"\s+([A-E]\)\s.+)$", text)
    if m:
        q_stem = text[:m.start()].strip()
        opt_raw = m.group(1).strip()
        opts = [o.strip() for o in re.split(r"\s+(?=[A-E]\)\s)", opt_raw) if o.strip()]
        return q_stem, opts
    return text, []


def emphasize_last_keyword(title: str) -> str:
    """Apply subtle italic serif emphasis on the final focus word if no <em> tag is present."""
    clean = html_lib.escape(prettify_prose(title))
    if "<em>" in title:
        return title
    words = clean.split()
    if len(words) <= 2:
        return clean
    words[-1] = f"<em>{words[-1]}</em>"
    return " ".join(words)


class MaarifCarouselGenerator:
    """Generates Açık Editoryal Stüdyo 1080x1350 Instagram Carousels via Chromium + SVG."""

    W = 1080
    H = 1350

    def __init__(
        self,
        output_dir: str = "dist/posts/maarif",
        copy_path: str = "data/maarif_v3_copy.json",
        fonts_dir: str = "assets/fonts/studio",
    ):
        self.output_dir = output_dir
        self.copy_path = copy_path
        self.fonts_dir = Path(fonts_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        self._v3_copy = self._load_copy_map()
        self._fonts_css = self._build_inlined_fonts_css()
        self._logo_uri = self._build_logo_uri()

    def _load_copy_map(self) -> Dict[str, Dict]:
        p = Path(self.copy_path)
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
        return {}

    def _build_inlined_fonts_css(self) -> str:
        css_file = self.fonts_dir / "fonts.css"
        if not css_file.exists():
            return ""
        css = css_file.read_text(encoding="utf-8")

        def repl(match):
            fname = match.group(1)
            fp = self.fonts_dir / fname
            if fp.exists():
                b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
                return f"url('data:font/woff2;base64,{b64}')"
            return match.group(0)

        return re.sub(r"url\(['\"]?([^)'\"]+\.woff2)['\"]?\)", repl, css)

    def _build_logo_uri(self) -> str:
        logo_path = Path("assets/images/mufit_hoca_logo.png")
        if not logo_path.exists():
            return ""
        b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"

    def _build_slide_configs(self, post: Dict) -> List[Dict]:
        post_num = int(post["post_num"])
        c_meta = self._v3_copy.get(str(post_num), {})

        eyebrow = c_meta.get("eyebrow") or f"{post['grade_label']}  ·  MATEMATİK"
        cover_title = c_meta.get("cover_title") or emphasize_last_keyword(post["topic"])
        cover_lead = concise_sentence(c_meta.get("cover_lead") or post["hook"], max_chars=92)

        # Slide 2: Visual logic + clean core formula line
        s2_title = c_meta.get("s2_title") or emphasize_last_keyword(post["topic"])
        formulas = post.get("formulas") or []
        f_main = latex_to_html(formulas[0]["latex"]) if formulas else html_lib.escape(prettify_prose(post["topic"]))
        sp0 = (post.get("summary_points") or [{}])[0]
        s2_note = concise_sentence(sp0.get("body") or post["hook"], max_chars=94)

        # Slide 3: Trap / Example visual + 1 key solution line
        et = post["example_or_trap"]
        is_trap = et.get("mode", "trap") == "trap"
        s3_eyebrow = "●  SINAV TUZAĞI" if is_trap else "◆  ÖRNEK ÇÖZÜM"
        s3_title = emphasize_last_keyword(et.get("title", "Kritik Nokta"))
        s3_lead = concise_sentence(et.get("prompt", ""), max_chars=98)
        s3_math = latex_to_html(et.get("solution_latex") or et.get("prompt_latex") or "")
        s3_note = concise_sentence(et.get("takeaway", ""), max_chars=96)

        # Slide 4: Visual challenge + clean option chips
        q = post["question"]
        q_stem, opts = split_question_and_options(q.get("prompt", ""))
        q_title = emphasize_last_keyword(q_stem)
        if opts:
            opts_html = '<div class="options">' + "".join(
                f'<div class="opt">{html_lib.escape(o)}</div>' for o in opts
            ) + "</div>"
        else:
            opts_html = '<div class="options"><div class="opt">Cevabını Yorumlara Yaz 💬</div></div>'

        return [
            {
                "slide_num": 1,
                "filename": f"post_{post_num:03d}_slide_1.jpg",
                "eyebrow": eyebrow,
                "title_html": cover_title,
                "lead": cover_lead,
                "h1_size": 66 if len(re.sub(r"<[^>]+>", "", cover_title)) < 42 else 56,
                "svg": render_svg_for_post(post_num, "cover"),
                "bottom_html": "",
                "footer_left": "Görsel Sezgi",
                "footer_right": "Kaydır →",
            },
            {
                "slide_num": 2,
                "filename": f"post_{post_num:03d}_slide_2.jpg",
                "eyebrow": "GÖRSEL MANTIK",
                "title_html": s2_title,
                "lead": "",
                "h1_size": 56 if len(re.sub(r"<[^>]+>", "", s2_title)) < 40 else 48,
                "svg": render_svg_for_post(post_num, "logic"),
                "bottom_html": (
                    f'<div class="bottom-math">'
                    f'<div class="math-big">{f_main}</div>'
                    f'<div class="math-note">{html_lib.escape(s2_note)}</div>'
                    f"</div>"
                ),
                "footer_left": "Formül Özeti",
                "footer_right": "Kaydır →",
            },
            {
                "slide_num": 3,
                "filename": f"post_{post_num:03d}_slide_3.jpg",
                "eyebrow": s3_eyebrow,
                "eyebrow_bg": "rgba(225,29,72,0.10)" if is_trap else "rgba(37,99,235,0.09)",
                "eyebrow_fg": PALETTE["red"] if is_trap else PALETTE["blue"],
                "bar_color": PALETTE["red"] if is_trap else PALETTE["blue"],
                "title_html": s3_title,
                "lead": s3_lead,
                "h1_size": 52 if len(re.sub(r"<[^>]+>", "", s3_title)) < 40 else 46,
                "svg": render_svg_for_post(post_num, "trap"),
                "bottom_html": (
                    f'<div class="bottom-math">'
                    f'<div class="math-big">{s3_math}</div>'
                    f'<div class="math-note">{html_lib.escape(s3_note)}</div>'
                    f"</div>"
                ),
                "footer_left": "Örnek Çözüm",
                "footer_right": "Sıra Sende →",
            },
            {
                "slide_num": 4,
                "filename": f"post_{post_num:03d}_slide_4.jpg",
                "eyebrow": "SIRA SENDE  ·  YORUMA YAZ",
                "title_html": q_title,
                "lead": "",
                "h1_size": 46 if len(q_stem) < 75 else (40 if len(q_stem) < 110 else 35),
                "svg": render_svg_for_post(post_num, "challenge"),
                "bottom_html": opts_html,
                "footer_left": "Doğru cevabı yoruma yaz",
                "footer_right": "Çözüm açıklamada 👇",
            },
        ]

    def _render_html(self, cfg: Dict) -> str:
        dots_html = "".join(
            f'<span class="dot {"active" if i + 1 == cfg["slide_num"] else ""}"></span>'
            for i in range(4)
        )
        eyebrow_bg = cfg.get("eyebrow_bg", "rgba(37, 99, 235, 0.09)")
        eyebrow_fg = cfg.get("eyebrow_fg", "#1D4ED8")
        bar_color = cfg.get("bar_color", PALETTE["blue"])
        logo_img = f'<img src="{self._logo_uri}" />' if self._logo_uri else ""

        return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<style>
  {self._fonts_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1350px; overflow: hidden;
    background-color: #F4F6FB;
    background-image:
      radial-gradient(circle at 86% 12%, rgba(37,99,235,0.11), transparent 42%),
      radial-gradient(circle at 12% 88%, rgba(225,29,72,0.08), transparent 40%),
      radial-gradient(rgba(15,23,42,0.08) 1px, transparent 1px),
      linear-gradient(155deg, #E8EEFF 0%, #F6F8FC 48%, #FFF0F3 100%);
    background-size: 100% 100%, 100% 100%, 28px 28px, 100% 100%;
    font-family: 'DM Sans', 'DejaVu Sans', sans-serif;
    color: #0F172A;
    display: flex; flex-direction: column; justify-content: space-between;
    padding: 50px 64px 46px 64px;
  }}
  .topbar {{
    display: flex; align-items: center; justify-content: space-between;
  }}
  .brand {{
    display: flex; align-items: center; gap: 12px;
  }}
  .brand img {{
    width: 42px; height: 42px; border-radius: 50%; object-fit: cover;
    border: 2px solid #2563EB;
  }}
  .handle {{
    font-size: 19px; font-weight: 600; color: #475569;
  }}
  .dots {{
    display: flex; align-items: center; gap: 8px;
  }}
  .dot {{
    width: 10px; height: 10px; border-radius: 999px;
    background: #64748B; opacity: 0.32;
  }}
  .dot.active {{
    width: 30px; background: #2563EB; opacity: 1;
  }}
  .head {{
    margin-top: 14px;
  }}
  .eyebrow {{
    display: inline-block;
    padding: 7px 16px; border-radius: 999px;
    background: {eyebrow_bg}; color: {eyebrow_fg};
    font-size: 17px; font-weight: 700; letter-spacing: 1.5px;
    text-transform: uppercase; margin-bottom: 12px;
  }}
  h1 {{
    font-family: 'Bricolage Grotesque', 'DM Sans', 'DejaVu Sans', sans-serif;
    font-size: {cfg['h1_size']}px; font-weight: 800;
    line-height: 1.09; letter-spacing: -1.4px; color: #0F172A;
  }}
  h1 em {{
    font-family: 'Fraunces', Georgia, serif;
    font-style: italic; font-weight: 700;
    color: #E11D48; letter-spacing: -0.4px;
  }}
  .lead {{
    margin-top: 12px; font-size: 24px; font-weight: 500;
    line-height: 1.36; color: #475569;
  }}
  .stage {{
    flex: 1; min-height: 0; margin: 18px 0 16px 0;
    border-radius: 36px;
    background: rgba(255, 255, 255, 0.92);
    border: 1.5px solid rgba(255, 255, 255, 0.96);
    box-shadow: 0 28px 72px -16px rgba(15, 23, 42, 0.11), 0 4px 16px rgba(15, 23, 42, 0.04);
    display: flex; align-items: center; justify-content: center;
    padding: 18px;
  }}
  .stage svg {{
    width: 100%; height: 100%; max-height: 100%;
  }}
  svg text {{
    font-family: 'DM Sans', 'DejaVu Sans', sans-serif;
  }}
  .bottom-math {{
    border-left: 5px solid {bar_color};
    padding: 2px 0 2px 20px;
    margin-bottom: 12px;
  }}
  .math-big {{
    font-family: 'Bricolage Grotesque', 'DM Sans', 'DejaVu Sans', sans-serif;
    font-size: 30px; font-weight: 700; color: #0F172A; line-height: 1.35;
  }}
  .math-note {{
    margin-top: 4px; font-size: 20px; font-weight: 500; color: #475569; line-height: 1.35;
  }}
  .frac {{
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; margin: 0 4px; font-size: 0.78em; line-height: 1.05;
  }}
  .frac .num {{
    border-bottom: 2px solid #0F172A; padding: 0 4px 2px 4px;
  }}
  .frac.nb .num {{
    border-bottom: none; padding-bottom: 2px;
  }}
  .frac .den {{
    padding: 2px 4px 0 4px;
  }}
  .binom {{
    display: inline-flex; align-items: center; vertical-align: middle; margin: 0 3px;
  }}
  .binom .bp {{
    font-size: 1.35em; font-weight: 400; line-height: 1;
  }}
  .sqrt .rad {{
    border-top: 2px solid #0F172A; padding-top: 1px; margin-left: 1px;
  }}
  .obar {{
    border-top: 2px solid #0F172A; padding-top: 1px;
  }}
  sub, sup {{
    font-size: 0.72em; line-height: 0;
  }}
  sub .frac {{
    font-size: 0.85em; vertical-align: sub; line-height: 1;
  }}
  .options {{
    display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 14px;
  }}
  .opt {{
    flex: 1 1 0; min-width: 160px;
    background: rgba(255, 255, 255, 0.95);
    border: 1.8px solid rgba(15, 23, 42, 0.10);
    border-radius: 20px; padding: 16px 18px; text-align: center;
    font-family: 'Bricolage Grotesque', 'DM Sans', 'DejaVu Sans', sans-serif;
    font-size: 26px; font-weight: 700; color: #0F172A;
    box-shadow: 0 10px 26px rgba(15,23,42,0.06);
  }}
  .footer {{
    display: flex; align-items: center; justify-content: space-between;
    font-size: 19px; font-weight: 600; color: #64748B;
  }}
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">
      {logo_img}
      <span class="handle">{BRAND_HANDLE}</span>
    </div>
    <div class="dots">{dots_html}</div>
  </div>

  <div class="head">
    <div class="eyebrow">{html_lib.escape(cfg['eyebrow'])}</div>
    <h1>{cfg['title_html']}</h1>
    {f'<div class="lead">{html_lib.escape(cfg["lead"])}</div>' if cfg.get("lead") else ''}
  </div>

  <div class="stage">
    {cfg['svg']}
  </div>

  <div>
    {cfg.get('bottom_html', '')}
    <div class="footer">
      <span>{html_lib.escape(cfg.get('footer_left', ''))}</span>
      <span>{html_lib.escape(cfg.get('footer_right', 'Kaydır →'))}</span>
    </div>
  </div>
</body>
</html>"""

    def generate_carousel(self, post: Dict) -> List[str]:
        configs = self._build_slide_configs(post)
        out_paths: List[str] = []

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                page = browser.new_page(viewport={"width": self.W, "height": self.H}, device_scale_factor=1)
                for cfg in configs:
                    html = self._render_html(cfg)
                    page.set_content(html, wait_until="load")
                    out_path = os.path.join(self.output_dir, cfg["filename"])
                    page.screenshot(path=out_path, type="jpeg", quality=94)
                    out_paths.append(out_path)
            finally:
                browser.close()
        return out_paths

    @staticmethod
    def prettify_caption_text(text: str) -> str:
        s = str(text or "")
        s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥").replace("->", "→").replace("<->", "↔")
        s = re.sub(r"(?<![a-zA-Z])pi(?![a-zA-Z])", "π", s)
        for p_src, p_dst in (("^2", "²"), ("^3", "³"), ("^4", "⁴"), ("^5", "⁵"), ("^6", "⁶"), ("^8", "⁸")):
            s = s.replace(p_src, p_dst)
        return s

    @staticmethod
    def build_caption(post: Dict) -> str:
        et = post["example_or_trap"]
        q = post["question"]
        pt = MaarifCarouselGenerator.prettify_caption_text
        summary_lines = "\n".join(
            f"🔹 {pt(sp['title'])}: {pt(sp['body'])}"
            for sp in post.get("summary_points", [])[:3]
        )
        tags = post.get("hashtags", "").strip()
        if "#antalya" not in tags.lower():
            tags = f"{tags} #antalya".strip()
        return (
            f"📌 {post['grade_label']} MATEMATİK | {pt(post['topic'])}\n"
            f"📚 {post['theme']} • Kazanım: {post['outcome_code']}\n\n"
            f"💡 {pt(post['hook'])}\n\n"
            f"📝 Kısa Konu Özeti:\n"
            f"{summary_lines}\n\n"
            f"🎯 Günün Püf Noktası ({pt(et['title'])}):\n"
            f"{pt(et['takeaway'])}\n\n"
            f"👇 4. slayttaki 'Sıra Sende' sorusunu önce kendi başına çöz ve cevabını yoruma yaz!\n"
            f"🔖 Sınav öncesi elinin altında olması için KAYDETMEYİ unutma.\n\n"
            f"— — —\n"
            f"✅ Çözüm Anahtarı (Kendini dene, sonra bak):\n"
            f"{pt(q['answer_key'])}\n\n"
            f"📍 Antalya  •  📲 {BRAND_HANDLE}\n"
            f"{tags}"
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate Maarif 4-slide Açık Editoryal Stüdyo Carousels")
    parser.add_argument("--post-num", type=int, nargs="+", default=[12], help="1-based post_num list to render")
    parser.add_argument("--curriculum", default="data/maarif_curriculum.json", help="Path to Maarif curriculum JSON")
    args = parser.parse_args()

    items = json.loads(Path(args.curriculum).read_text(encoding="utf-8"))
    by_num = {item["post_num"]: item for item in items}
    gen = MaarifCarouselGenerator()

    for num in args.post_num:
        if num not in by_num:
            raise SystemExit(f"Post #{num} not found in {args.curriculum}")
        paths = gen.generate_carousel(by_num[num])
        print(f"Rendered Post #{num} ({by_num[num]['grade_label']} - {by_num[num]['topic']}):")
        for p in paths:
            print("  ->", p)
