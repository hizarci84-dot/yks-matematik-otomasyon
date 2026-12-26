"""Kozmik Cam Bento (1080x1350) animated MP4 math video generator for Maarif Posts #1-#84."""

import asyncio
import base64
import html as html_lib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import edge_tts
from playwright.sync_api import sync_playwright

from engine.maarif_carousel_generator import (
    BRAND_HANDLE,
    concise_sentence,
    latex_to_html,
    prettify_prose,
    split_question_and_options,
)
from engine.maarif_video_scenes import render_animated_scene

SUB_TO_ASCII = str.maketrans("₀₁₂₃₄₅₆₇₈₉₊₋₍₎", "0123456789+-()")
SUP_TO_ASCII = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾", "0123456789+-()")


def clean_for_tts(text: str) -> str:
    """Convert mathematical prose/symbols cleanly into natural spoken Turkish."""
    s = re.sub(r"<[^>]+>", " ", str(text or ""))
    s = html_lib.unescape(s)
    s = prettify_prose(s)
    s = s.replace("²", " kare").replace("³", " küp")
    s = s.translate(SUB_TO_ASCII).translate(SUP_TO_ASCII)
    s = re.sub(r"%(\d+)", r"yüzde \1", s)
    s = re.sub(r"\|([^|]{1,18})\|", r" mutlak değer \1 ", s)
    s = s.replace("°", " derece")
    for src, dst in (
        ("Δ", " delta "),
        ("π", " pi "),
        ("α", " alfa "),
        ("θ", " teta "),
        ("∞", " sonsuz "),
        ("∀", " her "),
        ("∃", " en az bir "),
        ("∈", " elemanıdır "),
        ("∉", " elemanı değildir "),
        ("ℝ", " reel sayılar "),
        ("ℤ", " tam sayılar "),
        ("ℕ", " doğal sayılar "),
        ("ℚ'", " irrasyonel sayılar "),
        ("ℚ", " rasyonel sayılar "),
        ("∩", " kesişim "),
        ("∪", " birleşim "),
        ("≠", " eşit değildir "),
        ("≤", " küçük eşittir "),
        ("≥", " büyük eşittir "),
        ("⇒", " ise "),
        ("⇔", " ancak ve ancak "),
        ("→", " gider "),
        ("≈", " yaklaşık "),
        ("√", " karekök "),
        ("·", " çarpı "),
        ("×", " çarpı "),
        (" − ", " eksi "),
        (" + ", " artı "),
    ):
        s = s.replace(src, dst)
    for w_src, w_dst in (
        (r"\bsin\b", "sinüs"),
        (r"\bcos\b", "kosinüs"),
        (r"\btan\b", "tanjant"),
        (r"\bcot\b", "kotanjant"),
        (r"\blog\b", "logaritma"),
    ):
        s = re.sub(w_src, w_dst, s)
    s = re.sub(r"[$\\{}|#^_]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _style_headline(raw_title: str) -> str:
    """Convert <em>...</em> carousel accent into crisp Kozmik Cam Bento highlights."""
    if "<em>" in raw_title:
        return re.sub(
            r"<em>(.*?)</em>",
            r'<span class="c-cos em-hl">\1</span>',
            raw_title,
        )
    escaped = html_lib.escape(prettify_prose(raw_title))
    words = escaped.split()
    if len(words) > 2:
        words[-1] = f'<span class="c-cos em-hl">{words[-1]}</span>'
    return " ".join(words)


def _should_show_quiz_expr(post: Dict, q_stem: str) -> bool:
    """Display prompt_latex cleanly in Sahne 4 only when it states the problem without leaking answer."""
    latex = (post.get("question") or {}).get("prompt_latex", "").strip()
    if not latex:
        return False
    if "?" in latex:
        return True
    # Avoid leaking solution lines like 'f(2) = 11' or '%50 ve %50'
    ans = (post.get("question") or {}).get("answer_key", "").lower()
    if "⇒" in latex or r"\Rightarrow" in latex:
        return False
    if "=" in latex and len(q_stem) > 75 and ("=" in q_stem or "kaç" in q_stem.lower() or "nedir" in q_stem.lower()):
        return False
    if ans and len(latex) > 10 and latex.strip("$").lower() in ans:
        return False
    return True


def _probe_duration(media_path: Path) -> float:
    res = subprocess.run(
        ["ffmpeg", "-i", str(media_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return 3.5
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


async def _synthesize_segments(segments: List[Tuple[str, Path]], voice: str = "tr-TR-AhmetNeural"):
    for idx, (text, path) in enumerate(segments, start=1):
        last_err = None
        for attempt in range(3):
            try:
                comm = edge_tts.Communicate(text, voice, rate="+14%", pitch="+0Hz")
                await asyncio.wait_for(comm.save(str(path)), timeout=25)
                if path.exists() and path.stat().st_size > 256:
                    last_err = None
                    break
                raise RuntimeError("Empty TTS output received")
            except Exception as exc:
                last_err = exc
                print(f"  [TTS {idx}/{len(segments)} attempt {attempt + 1}] {exc}", flush=True)
                await asyncio.sleep(1.5 * (attempt + 1))
        if last_err is not None:
            raise last_err


def _mix_audio_segments(
    clips: List[Tuple[Path, float]],
    total_dur: float,
    out_m4a: Path,
    chime_times: Optional[List[float]] = None,
):
    cmd = ["ffmpeg", "-y"]
    for clip_path, _ in clips:
        cmd.extend(["-i", str(clip_path)])
    filter_parts = []
    labels = []
    for idx, (_, start_sec) in enumerate(clips):
        delay_ms = int(round(start_sec * 1000))
        lbl = f"a{idx}"
        filter_parts.append(f"[{idx}:a]aresample=44100,adelay={delay_ms}:all=1[{lbl}]")
        labels.append(f"[{lbl}]")

    # Gentle, royalty-free synthetic pentatonic transition cues at scene cuts
    chime_freqs = (523, 659, 784)
    for j, ct in enumerate(chime_times or []):
        if 0.05 < ct < total_dur - 0.15:
            freq = chime_freqs[j % len(chime_freqs)]
            delay_ms = int(round(ct * 1000))
            clbl = f"c{j}"
            filter_parts.append(
                f"sine=frequency={freq}:sample_rate=44100:duration=0.11,"
                f"afade=t=in:d=0.015,afade=t=out:st=0.03:d=0.08,"
                f"volume=0.055,adelay={delay_ms}:all=1[{clbl}]"
            )
            labels.append(f"[{clbl}]")

    filter_complex = (
        ";".join(filter_parts)
        + f";{''.join(labels)}amix=inputs={len(labels)}:duration=longest:normalize=0,apad[aout]"
    )
    cmd.extend([
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
        "-t", f"{total_dur:.3f}",
        str(out_m4a),
    ])
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg audio mix failed ({res.returncode}):\n{res.stderr[-800:]}")


class MaarifVideoGenerator:
    """Generates Kozmik Cam Bento animated MP4 math lessons (9:16 Reels or 4:5 Feed)."""

    W = 1080
    H = 1920
    FPS = 24
    ASPECT_HEIGHTS = {"4x5": 1350, "9x16": 1920}

    def __init__(
        self,
        output_dir: str = "dist/posts/maarif",
        copy_path: str = "data/maarif_v3_copy.json",
        fonts_dir: str = "assets/fonts/studio",
        voice: str = "tr-TR-AhmetNeural",
        aspect: str = "9x16",
    ):
        self.output_dir = output_dir
        self.copy_path = copy_path
        self.fonts_dir = Path(fonts_dir)
        self.voice = voice
        self.aspect = aspect if aspect in self.ASPECT_HEIGHTS else "9x16"
        self.H = self.ASPECT_HEIGHTS[self.aspect]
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
            fp = self.fonts_dir / match.group(1)
            if fp.exists():
                b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
                return f"url('data:font/woff2;base64,{b64}')"
            return match.group(0)

        return re.sub(r"url\(['\"]?([^)'\"]+\.woff2)['\"]?\)", repl, css)

    def _build_logo_uri(self) -> str:
        logo_path = Path("assets/images/mufit_hoca_logo.png")
        if not logo_path.exists():
            return ""
        return f"data:image/png;base64,{base64.b64encode(logo_path.read_bytes()).decode('ascii')}"

    def _build_scene_spec(self, post: Dict) -> Dict:
        post_num = int(post["post_num"])
        c_meta = self._v3_copy.get(str(post_num), {})
        scene = render_animated_scene(post_num)

        eyebrow = c_meta.get("eyebrow") or f"{post['grade_label']} · MATEMATİK"
        raw_h1 = c_meta.get("cover_title") or post["topic"]
        raw_h2 = c_meta.get("s2_title") or post["topic"]
        h1_html = _style_headline(raw_h1)
        h2_html = _style_headline(raw_h2)

        formulas = post.get("formulas") or []
        f_main_title = prettify_prose(formulas[0]["title"]) if formulas else prettify_prose(post["topic"])
        f_main_math = latex_to_html(formulas[0]["latex"]) if formulas else html_lib.escape(prettify_prose(post["topic"]))

        et = post["example_or_trap"]
        is_trap = et.get("mode", "trap") == "trap"
        hook_badge = f"SINAV TUZAĞI · #{post_num}/84" if is_trap else f"PRATİK KANIT · #{post_num}/84"
        grade_short = f"{post['grade']}. Sınıf"
        trap_title = concise_sentence(et.get("title", "Sınav Püf Noktası"), max_chars=54)
        trap_math = latex_to_html(et.get("solution_latex") or et.get("prompt_latex") or "")
        trap_takeaway = concise_sentence(et.get("takeaway", ""), max_chars=120)

        q = post["question"]
        q_stem, q_opts = split_question_and_options(q.get("prompt", ""))
        q_expr_html = latex_to_html(q["prompt_latex"]) if _should_show_quiz_expr(post, q_stem) else ""
        q_hint = concise_sentence(q.get("hint", ""), max_chars=106)

        # High-retention ~16-20s narration: crisp 1-sentence hook -> fast insight -> trap -> save+comment CTA
        v1_line = concise_sentence(raw_h1, max_chars=78)
        v2_line = concise_sentence(raw_h2, max_chars=78)
        v3_line = concise_sentence(et.get("takeaway", f_main_title), max_chars=82)

        voice_scripts = [
            clean_for_tts(v1_line),
            clean_for_tts(v2_line),
            clean_for_tts(f"Dikkat! {v3_line}"),
            clean_for_tts("Sıra sende! Cevabı tek harfle yoruma yaz, sınavdan önce bakmak için kaydet."),
        ]

        # Build option pills HTML (supports 3 or 4 options, plus open-ended fallback)
        if q_opts:
            opt_nodes = []
            for idx, opt_text in enumerate(q_opts):
                m = re.match(r"^([A-E])\)\s*(.+)$", opt_text.strip())
                letter = m.group(1) if m else chr(65 + idx)
                body = m.group(2) if m else opt_text.strip()
                opt_nodes.append(
                    f'<div id="q-opt-{idx}" class="q-opt">'
                    f'<span class="q-letter">{html_lib.escape(letter)}</span>'
                    f'<span>{html_lib.escape(body)}</span>'
                    f"</div>"
                )
            opts_html = "\n".join(opt_nodes)
            n_opts = len(q_opts)
        else:
            opts_html = (
                '<div id="q-opt-0" class="q-opt">'
                '<span class="q-letter">?</span>'
                '<span>Cevabını Yorumlara Yaz</span>'
                "</div>"
            )
            n_opts = 1

        # Avoid duplicating the same math equation across both stem and expr box
        norm_cmp = lambda s: s.replace("−", "-").replace("∘", "°").replace(" ", "").replace("·", "").replace("×", "").lower()
        expr_plain = norm_cmp(re.sub(r"<[^>]+>", "", q_expr_html).split("=")[0])
        stem_compact = norm_cmp(q_stem)
        if expr_plain and len(expr_plain) >= 6 and expr_plain in stem_compact:
            h4_html = '<span class="c-cos em-hl">En Sade</span> <span class="c-sin">Sonucu Bul!</span>'
            q_stem_html = ""
        elif len(q_stem) <= 44 and q_expr_html:
            h4_html = _style_headline(q_stem)
            q_stem_html = ""
        else:
            h4_html = '<span class="c-cos em-hl">Sıra</span> <span class="c-sin">Sende!</span>'
            q_stem_html = html_lib.escape(concise_sentence(q_stem, max_chars=142))

        return {
            "post_num": post_num,
            "eyebrow": eyebrow,
            "hook_badge": hook_badge,
            "is_trap": is_trap,
            "grade_short": grade_short,
            "h1_html": h1_html,
            "h2_html": h2_html,
            "h3_html": f'<span class="c-sin em-hl">{html_lib.escape(trap_title)}</span>',
            "h4_html": h4_html,
            "svg": scene["svg"],
            "pill_1": scene["pill_1"],
            "pill_2": scene["pill_2"],
            "f_main_title": html_lib.escape(f_main_title),
            "f_main_math": f_main_math,
            "trap_title": html_lib.escape(trap_title),
            "trap_math": trap_math or html_lib.escape(concise_sentence(et.get("solution", ""), max_chars=72)),
            "trap_takeaway": html_lib.escape(trap_takeaway),
            "q_stem_html": q_stem_html,
            "q_expr_html": q_expr_html,
            "q_hint_html": html_lib.escape(q_hint),
            "opts_html": opts_html,
            "n_opts": n_opts,
            "voice_scripts": voice_scripts,
        }

    def build_html(self, spec: Dict, timings: Dict[str, float], aspect: Optional[str] = None) -> str:
        logo_img = f'<img src="{self._logo_uri}" />' if self._logo_uri else ""
        t2, t3, t4, total = timings["t2"], timings["t3"], timings["t4"], timings["total"]
        eff_aspect = aspect if aspect in self.ASPECT_HEIGHTS else self.aspect
        is_reels = eff_aspect == "9x16"
        canvas_h = self.ASPECT_HEIGHTS[eff_aspect]

        # Instagram Reels 9:16 safe-zone coordinates (keeps content inside 4:5 center profile-grid crop
        # AND clear of Reels top header, right engagement icons, and bottom caption/audio bar)
        topbar_top = 162 if is_reels else 48
        headline_top = 278 if is_reels else 138
        headline_h = 148 if is_reels else 138
        headline_sz = 50 if is_reels else 48
        glass_top = 446 if is_reels else 282
        glass_h = 780 if is_reels else 736
        svg_top = 466 if is_reels else 280
        takeaway_top = 1260 if is_reels else 1055
        rule_top = 486 if is_reels else 332
        rule_right = 108 if is_reels else 94
        quiz_top = 452 if is_reels else 305
        quiz_left = 84 if is_reels else 100
        quiz_right = 112 if is_reels else 100
        footer_pos = "top: 1518px;" if is_reels else "bottom: 50px;"

        stem_sz = 33 if len(spec["q_stem_html"]) < 82 else 27
        expr_sz = 46 if len(re.sub(r"<[^>]+>", "", spec["q_expr_html"])) < 34 else 35
        rule1_sz = 34 if len(re.sub(r"<[^>]+>", "", spec["f_main_math"])) < 36 else 26
        rule2_sz = 30 if len(re.sub(r"<[^>]+>", "", spec["trap_math"])) < 38 else 24

        return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<style>
  {self._fonts_css}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: {canvas_h}px; overflow: hidden;
    background: linear-gradient(155deg, #0F172A 0%, #1E1B4B 48%, #090D1C 100%);
    font-family: 'DM Sans', 'DejaVu Sans', sans-serif;
    color: #F8FAFC;
    position: relative;
  }}

  .top-progress {{
    position: absolute; top: 0; left: 0; right: 0; height: 7px;
    background: rgba(255, 255, 255, 0.10);
  }}
  .top-fill {{
    height: 100%; width: 0%;
    background: linear-gradient(90deg, #4ADE80 0%, #38BDF8 50%, #FB923C 100%);
  }}
  .topbar {{
    position: absolute; top: {topbar_top}px; left: 68px; right: 68px;
    display: flex; align-items: center; justify-content: space-between;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; }}
  .brand img {{
    width: 40px; height: 40px; border-radius: 50%; object-fit: cover;
    border: 2px solid #4ADE80;
  }}
  .handle {{ font-size: 19px; font-weight: 600; color: #94A3B8; letter-spacing: 0.1px; }}
  .topic-tag {{
    padding: 8px 18px; border-radius: 999px;
    background: rgba(129, 140, 248, 0.18);
    border: 1px solid rgba(165, 180, 252, 0.34);
    font-size: 15.5px; font-weight: 800; letter-spacing: 1.2px;
    color: #C7D2FE; text-transform: uppercase;
    display: inline-flex; align-items: center; gap: 8px;
  }}
  .topic-tag svg {{ flex-shrink: 0; }}
  .topic-tag.hook-alert {{
    background: rgba(251, 146, 60, 0.20);
    border: 1.5px solid rgba(251, 146, 60, 0.58);
    color: #FDBA74;
    box-shadow: 0 0 24px rgba(251, 146, 60, 0.22);
  }}

  .glass-panel {{
    position: absolute; top: {glass_top}px; left: 54px; right: 54px; height: {glass_h}px;
    border-radius: 36px;
    background: rgba(255, 255, 255, 0.045);
    border: 1.5px solid rgba(255, 255, 255, 0.14);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.18), 0 28px 70px rgba(2,6,23,0.38);
    pointer-events: none;
  }}

  .headline-wrap {{
    position: absolute; top: {headline_top}px; left: 72px; right: 72px; height: {headline_h}px;
    display: flex; align-items: center; justify-content: center; text-align: center;
  }}
  .headline {{
    font-family: 'Bricolage Grotesque', 'DM Sans', sans-serif;
    font-size: {headline_sz}px; font-weight: 800; line-height: 1.14;
    letter-spacing: -1.0px; color: #F8FAFC;
  }}
  .c-cos {{ color: #4ADE80; }}
  .c-sin {{ color: #FB923C; }}
  .c-ok {{ color: #38BDF8; }}
  .em-hl {{ font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; }}

  .stage-svg {{
    position: absolute; top: {svg_top}px; left: 40px; width: 1000px; height: 740px;
  }}
  .stage-svg text {{ font-family: 'DM Sans', 'DejaVu Sans', sans-serif; }}

  .takeaway-wrap {{
    position: absolute; top: {takeaway_top}px; left: 72px; right: 72px; height: 132px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center;
  }}
  .takeaway-pill {{
    padding: 17px 38px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    border: 1.5px solid rgba(255, 255, 255, 0.20);
    box-shadow: 0 20px 44px rgba(2, 6, 23, 0.32);
    font-family: 'Bricolage Grotesque', 'DM Sans', sans-serif;
    font-size: 31px; font-weight: 700; letter-spacing: -0.3px;
  }}

  /* Act 3: Rule cards */
  .rule-layer {{
    position: absolute; top: {rule_top}px; left: 88px; right: {rule_right}px;
    display: flex; flex-direction: column; gap: 30px;
    opacity: 0; pointer-events: none;
  }}
  .rule-row {{
    padding: 34px 40px; border-radius: 26px;
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-left: 7px solid #FB923C;
    box-shadow: 0 20px 44px rgba(2, 6, 23, 0.32);
    display: flex; flex-direction: column; gap: 12px;
  }}
  .rule-row.blue {{ border-left-color: #4ADE80; }}
  .rule-kicker {{
    font-size: 18px; font-weight: 700; letter-spacing: 1.1px;
    text-transform: uppercase; color: #94A3B8;
  }}
  .rule-math {{
    font-family: 'Bricolage Grotesque', 'DM Sans', sans-serif;
    font-weight: 800; color: #F8FAFC; line-height: 1.3;
  }}
  .rule-foot {{
    text-align: center; margin-top: 10px; padding: 0 18px;
    font-size: 29px; font-weight: 700; line-height: 1.32; color: #38BDF8;
  }}

  /* Act 4: Clean quiz screen */
  .quiz-layer {{
    position: absolute; top: {quiz_top}px; left: {quiz_left}px; right: {quiz_right}px;
    display: flex; flex-direction: column; align-items: center;
    opacity: 0; pointer-events: none;
  }}
  .quiz-stem {{
    font-size: {stem_sz}px; font-weight: 600; line-height: 1.35;
    color: #E2E8F0; text-align: center; margin-bottom: 20px;
  }}
  .quiz-expr {{
    font-family: 'Bricolage Grotesque', 'DM Sans', sans-serif;
    font-size: {expr_sz}px; font-weight: 800; letter-spacing: -0.6px;
    color: #F8FAFC; text-align: center; margin-bottom: 20px; line-height: 1.3;
  }}
  .quiz-hint {{
    padding: 11px 26px; border-radius: 20px; max-width: 100%;
    background: rgba(251, 146, 60, 0.15);
    border: 1px solid rgba(251, 146, 60, 0.36);
    color: #FDBA74; font-size: 20px; font-weight: 600; line-height: 1.32;
    margin-bottom: 28px; text-align: center;
  }}
  .quiz-opts {{ width: 100%; display: flex; flex-direction: column; gap: 13px; }}
  .q-opt {{
    padding: 18px 30px; border-radius: 20px;
    background: rgba(255, 255, 255, 0.07);
    border: 1.5px solid rgba(255, 255, 255, 0.16);
    box-shadow: 0 16px 36px rgba(2, 6, 23, 0.28);
    font-family: 'Bricolage Grotesque', 'DM Sans', sans-serif;
    font-size: 29px; font-weight: 700; color: #F8FAFC;
    display: flex; align-items: center; gap: 22px;
  }}
  .q-letter {{
    width: 44px; height: 44px; flex-shrink: 0; border-radius: 13px;
    background: rgba(129, 140, 248, 0.22); color: #4ADE80;
    display: flex; align-items: center; justify-content: center;
    font-size: 23px; font-weight: 800;
  }}
  .quiz-cta {{
    margin-top: 20px; font-size: 24px; font-weight: 700; color: #FB923C;
    text-align: center; display: inline-flex; align-items: center; gap: 9px;
  }}
  .quiz-timer-track {{
    margin-top: 10px; width: 320px; height: 6px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.12); overflow: hidden;
  }}
  .quiz-timer-fill {{
    height: 100%; width: 100%; border-radius: 999px;
    background: linear-gradient(90deg, #4ADE80 0%, #38BDF8 50%, #FB923C 100%);
  }}
  .growth-bar {{
    margin-top: 14px; display: flex; gap: 12px; justify-content: center; flex-wrap: wrap;
  }}
  .g-chip {{
    padding: 7px 16px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.15);
    font-size: 17px; font-weight: 700; color: #CBD5E1;
    display: inline-flex; align-items: center; gap: 7px;
  }}

  /* Stacked CSS math styling for dark glass canvas */
  .frac {{
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; margin: 0 4px; font-size: 0.78em; line-height: 1.08;
  }}
  .frac .num {{ border-bottom: 2.5px solid #F8FAFC; padding: 0 5px 3px 5px; }}
  .frac.nb .num {{ border-bottom: none; padding-bottom: 2px; }}
  .frac .den {{ padding: 3px 5px 0 5px; }}
  .binom {{ display: inline-flex; align-items: center; vertical-align: middle; margin: 0 3px; }}
  .binom .bp {{ font-size: 1.65em; font-weight: 400; color: #94A3B8; line-height: 0.9; }}
  .sqrt {{ display: inline-flex; align-items: center; }}
  .sqrt .rad {{ border-top: 2.5px solid #F8FAFC; padding: 1px 4px 0 3px; }}
  .obar {{ border-top: 2.5px solid #F8FAFC; padding-top: 1px; }}

  .footer {{
    position: absolute; {footer_pos} left: 68px; right: 68px;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 18px; font-weight: 600; color: #94A3B8;
  }}
</style>
</head>
<body>
  <div id="orb1" style="position:absolute; top:-90px; right:-70px; width:560px; height:560px; border-radius:50%; background:radial-gradient(circle, rgba(99,102,241,0.34), transparent 70%); pointer-events:none;"></div>
  <div id="orb2" style="position:absolute; bottom:-100px; left:-90px; width:540px; height:540px; border-radius:50%; background:radial-gradient(circle, rgba(14,165,233,0.24), transparent 70%); pointer-events:none;"></div>

  <div id="glass-box" class="glass-panel"></div>
  <div class="top-progress"><div id="pfill" class="top-fill"></div></div>

  <div class="topbar">
    <div class="brand">{logo_img}<span class="handle">{BRAND_HANDLE} · {html_lib.escape(spec['grade_short'])}</span></div>
    <div id="topic-tag" class="topic-tag hook-alert"></div>
  </div>

  <div class="headline-wrap">
    <div id="headline" class="headline">{spec['h1_html']}</div>
  </div>

  {spec['svg']}

  <div id="takeaway-wrap" class="takeaway-wrap" style="opacity:0;">
    <div id="takeaway-pill" class="takeaway-pill"></div>
  </div>

  <div id="rule-layer" class="rule-layer">
    <div id="rule-r1" class="rule-row blue">
      <div class="rule-kicker">Temel Bağıntı · {spec['f_main_title']}</div>
      <div class="rule-math" style="font-size:{rule1_sz}px;">{spec['f_main_math']}</div>
    </div>
    <div id="rule-r2" class="rule-row">
      <div class="rule-kicker">Sınav Püf Noktası · {spec['trap_title']}</div>
      <div class="rule-math" style="font-size:{rule2_sz}px;">{spec['trap_math']}</div>
    </div>
    <div id="rule-foot" class="rule-foot">{spec['trap_takeaway']}</div>
  </div>

  <div id="quiz-layer" class="quiz-layer">
    {f'<div class="quiz-stem">{spec["q_stem_html"]}</div>' if spec["q_stem_html"] else ''}
    {f'<div class="quiz-expr">{spec["q_expr_html"]}</div>' if spec["q_expr_html"] else ''}
    {f'<div class="quiz-hint">İpucu: {spec["q_hint_html"]}</div>' if spec["q_hint_html"] else ''}
    <div class="quiz-opts">
      {spec['opts_html']}
    </div>
    <div id="quiz-cta" class="quiz-cta" style="opacity:0;">
      <span>Tek harfle yoruma yaz</span>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FB923C" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/></svg>
    </div>
    <div id="quiz-timer-track" class="quiz-timer-track" style="opacity:0;"><div id="quiz-timer-fill" class="quiz-timer-fill"></div></div>
    <div id="growth-bar" class="growth-bar" style="opacity:0;">
      <span class="g-chip"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#4ADE80" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>Sınav İçin Kaydet</span>
      <span class="g-chip"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>Arkadaşına Gönder</span>
      <span class="g-chip"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#FB923C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>Seri #{spec['post_num']}/84</span>
    </div>
  </div>

  <div class="footer">
    <span id="f-step">01 / 04 · Görsel Sezgi</span>
    <span>{BRAND_HANDLE} · Antalya</span>
  </div>

<script>
(() => {{
const T2 = {t2:.3f};
const T3 = {t3:.3f};
const T4 = {t4:.3f};
const TOTAL = {total:.3f};
const N_OPTS = {spec['n_opts']};
const H1_HTML = {json.dumps(spec['h1_html'])};
const H2_HTML = {json.dumps(spec['h2_html'])};
const H3_HTML = {json.dumps(spec['h3_html'])};
const H4_HTML = {json.dumps(spec['h4_html'])};
const PILL1_HTML = {json.dumps(spec['pill_1'])};
const PILL2_HTML = {json.dumps(spec['pill_2'])};
const EYEBROW_1_HTML = {json.dumps(
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#FDBA74" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
    + ('<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
       if spec['is_trap'] else '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>')
    + '</svg>' + html_lib.escape(spec['hook_badge'])
)};
const EYEBROW_2 = {json.dumps(spec['eyebrow'])};

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const norm = (t, t0, t1) => clamp((t - t0) / Math.max(0.001, t1 - t0), 0, 1);
const easeOut = x => 1 - Math.pow(1 - x, 3);
const easeInOut = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

// Compress Act 2 relative offsets (0.70x) so animated proof completes rapidly inside high-retention window
const parseT = (v) => {{
  if (v === undefined || v === null || v === '') return 0;
  const s = String(v).trim();
  if (s.startsWith('s2')) return T2 + parseFloat(s.slice(2) || '0') * 0.70;
  if (s.startsWith('s3')) return T3 + parseFloat(s.slice(2) || '0') * 0.75;
  return parseFloat(s);
}};

// Pre-cache path lengths for smooth progressive SVG drawing
const drawEls = Array.from(document.querySelectorAll('.anim-draw')).map(el => {{
  let len = 1000;
  try {{ len = el.getTotalLength(); }} catch (e) {{}}
  el.style.strokeDasharray = len.toFixed(1);
  return {{ el, len, t0: parseT(el.dataset.t0), t1: parseT(el.dataset.t1) }};
}});

const fadeEls = Array.from(document.querySelectorAll('.anim-fade')).map(el => ({{
  el,
  t0: parseT(el.dataset.t0),
  t1: parseT(el.dataset.t1),
  out0: el.dataset.out0 !== undefined ? parseT(el.dataset.out0) : null,
  out1: el.dataset.out1 !== undefined ? parseT(el.dataset.out1) : null,
}}));

const rotEls = Array.from(document.querySelectorAll('.anim-rot')).map(el => {{
  const parts = (el.dataset.rot || '').split(',');
  return {{
    el, cx: parseFloat(parts[0]), cy: parseFloat(parts[1]),
    d0: parseFloat(parts[2]), d1: parseFloat(parts[3]),
    t0: parseT(parts[4]), t1: parseT(parts[5]),
  }};
}});

const moveEls = Array.from(document.querySelectorAll('.anim-move')).map(el => {{
  const parts = (el.dataset.move || '').split(',');
  return {{
    el, x0: parseFloat(parts[0]), y0: parseFloat(parts[1]),
    x1: parseFloat(parts[2]), y1: parseFloat(parts[3]),
    t0: parseT(parts[4]), t1: parseT(parts[5]),
  }};
}});

window.seek = function(t) {{
  document.getElementById('pfill').style.width = clamp(t / TOTAL * 100, 0, 100).toFixed(2) + '%';

  const o1 = document.getElementById('orb1');
  const o2 = document.getElementById('orb2');
  const p = t / TOTAL;
  o1.style.transform = `translate(${{(-45 * Math.sin(p * Math.PI)).toFixed(1)}}px, ${{(38 * Math.cos(p * Math.PI)).toFixed(1)}}px)`;
  o2.style.transform = `translate(${{(42 * Math.sin(p * Math.PI)).toFixed(1)}}px, ${{(-34 * Math.cos(p * Math.PI)).toFixed(1)}}px)`;

  drawEls.forEach(d => {{
    let prog;
    if (d.t0 < T2) {{
      // Zero-wait Frame 0: Act 1 strokes start 45% visible and finish briskly by 0.75s
      prog = clamp(0.45 + 0.55 * easeOut(norm(t, 0, Math.min(0.75, Math.max(0.35, d.t1 - d.t0)))), 0, 1);
    }} else {{
      prog = easeOut(norm(t, d.t0, d.t1));
    }}
    d.el.style.strokeDashoffset = (d.len * (1 - prog)).toFixed(1);
    d.el.style.opacity = prog > 0.01 ? '1' : '0';
  }});

  fadeEls.forEach(f => {{
    let op;
    if (f.t0 < T2) {{
      const t0Fast = Math.min(f.t0 * 0.22, 0.18);
      const t1Fast = Math.min(Math.max(t0Fast + 0.35, f.t1 * 0.38), 0.72);
      const base = f.t0 <= 0.65 ? 0.40 : 0.0;
      op = base + (1 - base) * easeOut(norm(t, t0Fast, t1Fast));
    }} else {{
      op = easeOut(norm(t, f.t0, f.t1));
    }}
    if (f.out0 !== null && f.out1 !== null) {{
      op *= (1 - easeOut(norm(t, f.out0, f.out1)));
    }}
    f.el.setAttribute('opacity', op.toFixed(3));
  }});

  rotEls.forEach(r => {{
    const prog = easeInOut(norm(t, r.t0, r.t1));
    const ang = r.d0 + (r.d1 - r.d0) * prog;
    r.el.setAttribute('transform', `rotate(${{ang.toFixed(2)}} ${{r.cx}} ${{r.cy}})`);
  }});

  moveEls.forEach(m => {{
    const prog = easeInOut(norm(t, m.t0, m.t1));
    const dx = m.x0 + (m.x1 - m.x0) * prog;
    const dy = m.y0 + (m.y1 - m.y0) * prog;
    m.el.setAttribute('transform', `translate(${{dx.toFixed(2)}} ${{dy.toFixed(2)}})`);
  }});

  const headline = document.getElementById('headline');
  const tag = document.getElementById('topic-tag');
  const diag = document.getElementById('diagram-layer');
  const glassBox = document.getElementById('glass-box');
  const twWrap = document.getElementById('takeaway-wrap');
  const twPill = document.getElementById('takeaway-pill');
  const ruleLayer = document.getElementById('rule-layer');
  const quizLayer = document.getElementById('quiz-layer');
  const fStep = document.getElementById('f-step');

  if (t < T2) {{
    tag.innerHTML = EYEBROW_1_HTML;
    tag.classList.add('hook-alert');
    headline.innerHTML = H1_HTML;
    diag.style.opacity = 1;
    glassBox.style.opacity = 1;
    ruleLayer.style.opacity = 0;
    quizLayer.style.opacity = 0;
    twWrap.style.opacity = (0.35 + 0.65 * easeOut(norm(t, 0.0, 0.45))).toFixed(3);
    twPill.innerHTML = PILL1_HTML;
    fStep.textContent = '01 / 04 · Kanca & Sezgi';
  }} else if (t < T3) {{
    tag.textContent = EYEBROW_2;
    tag.classList.remove('hook-alert');
    headline.innerHTML = H2_HTML;
    const diagOut = 1 - easeOut(norm(t, T3 - 0.32, T3));
    diag.style.opacity = diagOut.toFixed(3);
    glassBox.style.opacity = diagOut.toFixed(3);
    ruleLayer.style.opacity = 0;
    quizLayer.style.opacity = 0;
    twWrap.style.opacity = (easeOut(norm(t, T2 + 0.45, T2 + 1.05)) * diagOut).toFixed(3);
    twPill.innerHTML = PILL2_HTML;
    fStep.textContent = '02 / 04 · Canlı Kanıt';
  }} else if (t < T4) {{
    tag.textContent = 'ALTIN KURAL';
    tag.classList.remove('hook-alert');
    headline.innerHTML = H3_HTML;
    diag.style.opacity = 0;
    glassBox.style.opacity = 0;
    twWrap.style.opacity = 0;
    quizLayer.style.opacity = 0;
    const rOut = 1 - easeOut(norm(t, T4 - 0.30, T4));
    const rIn = easeOut(norm(t, T3, T3 + 0.35));
    ruleLayer.style.opacity = (rIn * rOut).toFixed(3);
    const r1 = document.getElementById('rule-r1');
    const r2 = document.getElementById('rule-r2');
    const rFoot = document.getElementById('rule-foot');
    r1.style.opacity = easeOut(norm(t, T3 + 0.05, T3 + 0.45)).toFixed(3);
    r2.style.opacity = easeOut(norm(t, T3 + 0.65, T3 + 1.15)).toFixed(3);
    rFoot.style.opacity = easeOut(norm(t, T3 + 1.40, T3 + 1.95)).toFixed(3);
    const pulse = 0.5 + 0.5 * Math.sin(Math.max(0, t - (T3 + 1.2)) * 3.8);
    const glow = (0.20 + 0.32 * pulse).toFixed(2);
    r2.style.boxShadow = `0 20px 44px rgba(2, 6, 23, 0.32), 0 0 ${{(26 + 24 * pulse).toFixed(0)}}px rgba(251, 146, 60, ${{glow}})`;
    r2.style.transform = `scale(${{(1 + 0.012 * pulse * easeOut(norm(t, T3 + 1.2, T3 + 1.8))).toFixed(4)}})`;
    fStep.textContent = '03 / 04 · Sınav Püf Noktası';
  }} else {{
    tag.textContent = 'SIRA SENDE';
    tag.classList.add('hook-alert');
    headline.innerHTML = H4_HTML;
    diag.style.opacity = 0;
    glassBox.style.opacity = 0;
    twWrap.style.opacity = 0;
    ruleLayer.style.opacity = 0;
    quizLayer.style.opacity = easeOut(norm(t, T4, T4 + 0.35)).toFixed(3);
    for (let i = 0; i < N_OPTS; i++) {{
      const el = document.getElementById('q-opt-' + i);
      if (!el) continue;
      const ts = T4 + 0.25 + i * 0.24;
      const pOpt = easeOut(norm(t, ts, ts + 0.32));
      el.style.opacity = pOpt.toFixed(3);
      el.style.transform = `translateY(${{((1 - pOpt) * 14).toFixed(1)}}px)`;
    }}
    const ctaStart = T4 + 0.35 + N_OPTS * 0.24;
    const ctaOp = easeOut(norm(t, ctaStart, ctaStart + 0.35)).toFixed(3);
    document.getElementById('quiz-cta').style.opacity = ctaOp;
    document.getElementById('quiz-timer-track').style.opacity = ctaOp;
    document.getElementById('growth-bar').style.opacity = ctaOp;
    const remFrac = 1 - norm(t, ctaStart + 0.2, TOTAL - 0.15);
    document.getElementById('quiz-timer-fill').style.width = (clamp(remFrac, 0, 1) * 100).toFixed(2) + '%';
    fStep.textContent = '04 / 04 · Kaydet & Yorumla';
  }}
}};
}})();
</script>
</body>
</html>"""

    def generate_video(self, post: Dict, aspect: Optional[str] = None) -> Dict:
        """Render animated 9:16 (1080x1920) or 4:5 (1080x1350) MP4 with synced Turkish voiceover."""
        t0 = time.time()
        post_num = int(post["post_num"])
        eff_aspect = aspect if aspect in self.ASPECT_HEIGHTS else self.aspect
        canvas_h = self.ASPECT_HEIGHTS[eff_aspect]
        spec = self._build_scene_spec(post)
        out_mp4 = Path(self.output_dir) / f"post_{post_num:03d}.mp4"

        with tempfile.TemporaryDirectory(prefix=f"maarif_v_{post_num:03d}_") as tmp:
            tmp_dir = Path(tmp)
            segments = [
                (txt, tmp_dir / f"s{i + 1}.mp3")
                for i, txt in enumerate(spec["voice_scripts"])
            ]
            print(f"[Video #{post_num:03d}] Synthesizing 4 Turkish TTS segments...", flush=True)
            asyncio.run(_synthesize_segments(segments, voice=self.voice))
            durs = [_probe_duration(p) for _, p in segments]

            s1_start = 0.06
            t2 = max(2.4, s1_start + durs[0] + 0.18)
            t3 = max(t2 + 2.7, t2 + durs[1] + 0.28)
            t4 = max(t3 + 2.5, t3 + durs[2] + 0.25)
            total = t4 + durs[3] + 1.25

            mixed_m4a = tmp_dir / "mixed.m4a"
            clips = [
                (segments[0][1], s1_start),
                (segments[1][1], t2 + 0.08),
                (segments[2][1], t3 + 0.08),
                (segments[3][1], t4 + 0.08),
            ]
            _mix_audio_segments(clips, total, mixed_m4a, chime_times=[t2, t3, t4])

            timings = {"t2": t2, "t3": t3, "t4": t4, "total": total}
            html = self.build_html(spec, timings, aspect=eff_aspect)
            total_frames = int(math.ceil(total * self.FPS))
            print(f"[Video #{post_num:03d} | {eff_aspect} {self.W}x{canvas_h}] Audio={total:.2f}s -> Rendering {total_frames} frames @ {self.FPS}fps...", flush=True)

            ffmpeg_cmd = [
                "ffmpeg", "-y",
                "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(self.FPS), "-i", "-",
                "-i", str(mixed_m4a),
                "-vf", "scale=in_range=full:out_range=tv,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "copy",
                "-t", f"{total:.3f}",
                "-movflags", "+faststart",
                str(out_mp4),
            ]

            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                try:
                    page = browser.new_page(viewport={"width": self.W, "height": canvas_h}, device_scale_factor=1)
                    page.set_content(html, wait_until="load")

                    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                    for frame_idx in range(total_frames):
                        t = frame_idx / self.FPS
                        page.evaluate(f"window.seek({t:.4f})")
                        jpg_bytes = page.screenshot(type="jpeg", quality=90)
                        proc.stdin.write(jpg_bytes)
                    proc.stdin.close()
                    stderr = proc.stderr.read().decode("utf-8", "ignore")
                    rc = proc.wait()
                    if rc != 0:
                        raise RuntimeError(f"FFmpeg encode failed ({rc}):\n{stderr[-900:]}")
                finally:
                    browser.close()

        thumb_offset_ms = int(round((t2 + min(2.2, (t3 - t2) * 0.75)) * 1000))
        size_mb = out_mp4.stat().st_size / (1024 * 1024)
        print(
            f"Rendered Maarif Video #{post_num:03d}: {out_mp4} "
            f"({total:.1f}s, {size_mb:.2f} MB in {time.time() - t0:.1f}s)"
        )
        return {
            "video_path": str(out_mp4),
            "aspect": eff_aspect,
            "resolution": f"{self.W}x{canvas_h}",
            "duration_sec": round(total, 2),
            "thumb_offset_ms": thumb_offset_ms,
            "size_mb": round(size_mb, 2),
        }

    @staticmethod
    def build_caption(post: Dict) -> str:
        et = post["example_or_trap"]
        q = post["question"]
        pt = prettify_prose
        summary_lines = "\n".join(
            f"🔹 {pt(sp['title'])}: {pt(sp['body'])}"
            for sp in post.get("summary_points", [])[:3]
        )
        # Keep strictly <= 5 focused hashtags per Instagram 2025-2026 discovery guidance, always preserving #antalya
        raw_tags = [t for t in post.get("hashtags", "").strip().split() if t.startswith("#")]
        non_geo = []
        for t in raw_tags:
            tl = t.lower()
            if tl == "#antalya":
                continue
            if tl not in [x.lower() for x in non_geo]:
                non_geo.append(t)
        tags = " ".join(non_geo[:4] + ["#antalya"])
        return (
            f"🎬 MAARİF 84 SERİ · BÖLÜM {post['post_num']}/84 | {post['grade_label']} MATEMATİK\n"
            f"📌 {pt(post['topic'])} ({post['outcome_code']})\n\n"
            f"💡 {pt(post['hook'])}\n\n"
            f"📝 Kısa Konu Özeti:\n"
            f"{summary_lines}\n\n"
            f"🎯 Sınav Püf Noktası ({pt(et['title'])}):\n"
            f"{pt(et['takeaway'])}\n\n"
            f"👇 Videonun sonundaki 'Sıra Sende' sorusunun cevabını TEK HARFLE yoruma yaz!\n"
            f"🔖 Sınav öncesi tekrar için KAYDET · ✈️ Bu hatayı yapan arkadaşına GÖNDER.\n"
            f"➕ Tüm 84 bölümü kaçırmamak için {BRAND_HANDLE} hesabını takip et.\n\n"
            f"— — —\n"
            f"✅ Çözüm Anahtarı (Kendini dene, sonra bak):\n"
            f"{pt(q['answer_key'])}\n\n"
            f"📍 Antalya  •  📲 {BRAND_HANDLE}\n"
            f"{tags}"
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate Maarif Kozmik Cam Bento animated videos")
    parser.add_argument("--post-num", type=int, nargs="+", default=[15], help="1-based post_num list to render")
    parser.add_argument("--aspect", choices=["9x16", "4x5"], default="9x16", help="Video aspect ratio (9x16 Reels or 4x5 Feed)")
    parser.add_argument("--curriculum", default="data/maarif_curriculum.json", help="Curriculum JSON path")
    args = parser.parse_args()

    items = json.loads(Path(args.curriculum).read_text(encoding="utf-8"))
    by_num = {item["post_num"]: item for item in items}
    gen = MaarifVideoGenerator(aspect=args.aspect)
    for num in args.post_num:
        if num not in by_num:
            raise SystemExit(f"Post #{num} not found in {args.curriculum}")
        info = gen.generate_video(by_num[num])
        print("Output:", info)
