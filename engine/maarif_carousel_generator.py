import io
import json
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image, ImageDraw, ImageFont


BRAND_NAME = "MÜFİT HOCA İLE MATEMATİK"
BRAND_HANDLE = "@mufithocailematematik"

GRADE_ACCENTS = {
    9: "#047857",   # Deep emerald teal
    10: "#1D4ED8",  # Vibrant cobalt blue
    11: "#6D28D9",  # Deep royal violet
    12: "#BE123C",  # Crimson rose
}

CANVAS_BG = "#EEF3F9"      # Cool blueprint ice-slate
GRID_LINE = "#E0E8F2"      # Subtle math notebook grid
SHADOW_BG = "#DAE3EF"      # Soft elevation shadow
CARD_BG = "#FFFFFF"        # Crisp pure white cards
TINT_BG = "#EFF6FF"        # Cool sky-blue tint well
SLATE_BORDER = "#CBD5E1"   # Cool slate border
TINT_BORDER = "#BFDBFE"    # Soft blue border
SLATE_SOFT = "#CBD5E1"
BRAND_ACCENT = "#1E40AF"   # Deep modern cobalt accent
INK = "#0F172A"            # Midnight slate ink
BODY_INK = "#1E293B"       # Slate-800 readable body
MUTED_INK = "#475569"      # Slate-600 muted text


class MaarifCarouselGenerator:
    """Generates 4-slide 1080x1350 (4:5) Instagram Feed Carousels for 9-12 Maarif Matematik."""

    W = 1080
    H = 1350

    def __init__(self, output_dir="dist/posts/maarif"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self._load_fonts()
        self.logo_cache = {}

    def _load_fonts(self):
        fonts_dir = os.path.join("assets", "fonts")
        self.font_paths = {
            "title_bold": os.path.join(fonts_dir, "TitleBold.ttf"),
            "title": os.path.join(fonts_dir, "Title.ttf"),
            "body_bold": os.path.join(fonts_dir, "BodyBold.ttf"),
            "body": os.path.join(fonts_dir, "Body.ttf"),
            "serif_bold": os.path.join(fonts_dir, "SerifBold.ttf"),
            "serif": os.path.join(fonts_dir, "Serif.ttf"),
        }

    def _font(self, role, size):
        path = self.font_paths.get(role, "")
        try:
            if path and os.path.exists(path):
                return ImageFont.truetype(path, size)
        except Exception:
            pass
        for fallback in ("arialbd.ttf" if "bold" in role else "arial.ttf", "DejaVuSans.ttf"):
            try:
                return ImageFont.truetype(fallback, size)
            except Exception:
                continue
        return ImageFont.load_default()

    def _get_circular_logo(self, size):
        if size in self.logo_cache:
            return self.logo_cache[size]
        logo_path = os.path.join("assets", "images", "mufit_hoca_logo.png")
        if not os.path.exists(logo_path):
            return None
        raw = Image.open(logo_path).convert("RGBA")
        w, h = raw.size
        sq = min(w, h)
        left, top = (w - sq) // 2, (h - sq) // 2
        cropped = raw.crop((left, top, left + sq, top + sq)).resize((size, size), Image.Resampling.LANCZOS)

        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.paste(cropped, (0, 0), mask)

        ring = ImageDraw.Draw(out)
        ring.ellipse((1, 1, size - 2, size - 2), outline="#1E293B", width=max(3, size // 28))
        self.logo_cache[size] = out
        return out

    def _prettify_prose(self, text, role="body"):
        """Converts ASCII math idioms into clean supported TTF glyphs."""
        s = str(text or "")
        s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥")
        s = re.sub(r"\bpi\b", "π", s)
        for p_src, p_dst in (("^2", "²"), ("^3", "³"), ("^4", "⁴"), ("^5", "⁵"), ("^6", "⁶"), ("^8", "⁸")):
            s = s.replace(p_src, p_dst)
        if role == "body":
            s = s.replace("->", "→").replace("<->", "↔")
        return s

    def _wrap_px(self, draw, text, font, max_w):
        """Wraps text accurately by measured pixel width."""
        lines = []
        for para in str(text or "").split("\n"):
            words = para.split()
            if not words:
                lines.append("")
                continue
            curr = words[0]
            for word in words[1:]:
                cand = f"{curr} {word}"
                bbox = draw.textbbox((0, 0), cand, font=font)
                if (bbox[2] - bbox[0]) <= max_w:
                    curr = cand
                else:
                    lines.append(curr)
                    curr = word
            lines.append(curr)
        return lines

    def _fit_wrapped(self, draw, text, role, start_size, min_size, max_w, max_h, line_gap=8):
        """Finds largest font size between start_size and min_size fitting inside max_w x max_h."""
        for size in range(start_size, min_size - 1, -2):
            font = self._font(role, size)
            lines = self._wrap_px(draw, text, font, max_w)
            lh = int(size * 1.25) + line_gap
            total_h = len(lines) * lh - line_gap
            if total_h <= max_h:
                return font, lines, lh, total_h
        font = self._font(role, min_size)
        lines = self._wrap_px(draw, text, font, max_w)
        lh = int(min_size * 1.25) + line_gap
        return font, lines, lh, len(lines) * lh - line_gap

    def _render_mathtext(self, latex_str, max_w, max_h, color=INK, fontsize=20, dpi=220):
        """Renders mathtext expression to cropped RGBA Image scaled safely within max_w x max_h."""
        if not latex_str:
            return None
        expr = latex_str.strip()
        if not expr.startswith("$"):
            expr = f"${expr}$"

        fig = Figure(figsize=(10, 2.2), dpi=dpi)
        canvas = FigureCanvasAgg(fig)
        fig.patch.set_alpha(0.0)
        fig.text(
            0.5,
            0.5,
            expr,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=color,
            math_fontfamily="stix",
        )
        buf = io.BytesIO()
        canvas.print_figure(buf, format="png", facecolor="none", edgecolor="none", dpi=dpi)
        buf.seek(0)
        raw = Image.open(buf).convert("RGBA")
        bbox = raw.getbbox()
        if not bbox:
            return None
        # Add tiny symmetric padding around glyph bounds so ascenders/descenders never clip
        x0 = max(0, bbox[0] - 6)
        y0 = max(0, bbox[1] - 6)
        x1 = min(raw.width, bbox[2] + 6)
        y1 = min(raw.height, bbox[3] + 6)
        cropped = raw.crop((x0, y0, x1, y1))

        scale = min(1.0, max_w / max(1, cropped.width), max_h / max(1, cropped.height))
        if scale < 1.0:
            nw = max(1, int(cropped.width * scale))
            nh = max(1, int(cropped.height * scale))
            cropped = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        return cropped

    def _paste_rgba(self, canvas, overlay, x, y):
        if overlay is not None:
            canvas.paste(overlay, (int(x), int(y)), overlay)

    def _draw_base_frame(self, draw, accent_color):
        W, H = self.W, self.H
        # Subtle mathematical graph-paper grid across cool slate canvas
        step = 54
        for gx in range(step, W, step):
            draw.line([gx, 12, gx, H - 12], fill=GRID_LINE, width=1)
        for gy in range(step, H, step):
            draw.line([0, gy, W, gy], fill=GRID_LINE, width=1)

        # Crisp modern top/bottom grade bar & rounded slate frame
        draw.rectangle([0, 0, W, 12], fill=accent_color)
        draw.rectangle([0, H - 12, W, H], fill=accent_color)
        draw.rounded_rectangle([24, 24, W - 24, H - 24], radius=24, outline=SLATE_BORDER, width=2)

    def _draw_card(self, draw, box, radius=18, fill=CARD_BG, outline=SLATE_BORDER, width=2):
        x0, y0, x1, y1 = box
        draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=radius, fill=SHADOW_BG)
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)

    def _draw_pill(self, draw, x, y, text, font, bg_color, fg_color="#FFFFFF", pad_x=22, pad_y=9, radius=18, outline=None):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pw = tw + 2 * pad_x
        ph = th + 2 * pad_y
        draw.rounded_rectangle([x, y, x + pw, y + ph], radius=radius, fill=bg_color, outline=outline, width=2 if outline else 0)
        draw.text((x + pad_x, y + pad_y - bbox[1] // 2), text, fill=fg_color, font=font)
        return pw, ph

    def _draw_compact_header(self, img, draw, post, slide_num):
        accent = GRADE_ACCENTS.get(post["grade"], BRAND_ACCENT)
        logo = self._get_circular_logo(64)
        if logo:
            self._paste_rgba(img, logo, 64, 52)
        brand_x = 142
        draw.text((brand_x, 58), BRAND_NAME, fill=INK, font=self._font("title_bold", 22))
        draw.text((brand_x, 87), BRAND_HANDLE, fill=accent, font=self._font("body_bold", 20))

        # Right side: Grade pill + slide indicator 2 / 4
        f_pill = self._font("body_bold", 20)
        slide_txt = f"{slide_num} / 4"
        sw_bbox = draw.textbbox((0, 0), slide_txt, font=f_pill)
        s_pw = (sw_bbox[2] - sw_bbox[0]) + 34
        self._draw_pill(draw, self.W - 64 - s_pw, 64, slide_txt, f_pill, CARD_BG, fg_color=INK, pad_x=17, pad_y=9, outline=SLATE_BORDER)

        g_txt = post["grade_label"]
        gw_bbox = draw.textbbox((0, 0), g_txt, font=f_pill)
        g_pw = (gw_bbox[2] - gw_bbox[0]) + 36
        self._draw_pill(draw, self.W - 64 - s_pw - 12 - g_pw, 64, g_txt, f_pill, accent, fg_color="#FFFFFF", pad_x=18, pad_y=9)

        draw.line([64, 132, self.W - 64, 132], fill=SLATE_SOFT, width=2)
        return 154

    def _draw_footer(self, draw, cta_text, accent_color):
        draw.line([64, 1236, self.W - 64, 1236], fill=SLATE_SOFT, width=1)
        f_cta = self._font("body_bold", 22)
        cta_text = self._prettify_prose(cta_text, role="body")
        bbox = draw.textbbox((0, 0), cta_text, font=f_cta)
        tw = bbox[2] - bbox[0]
        pw = tw + 56
        px = (self.W - pw) // 2
        draw.rounded_rectangle([px, 1252, px + pw, 1300], radius=22, fill=CARD_BG, outline=accent_color, width=2)
        draw.text(((self.W - tw) // 2, 1261), cta_text, fill=accent_color, font=f_cta)

    # =========================================================================
    # SLIDE 1: KAPAK
    # =========================================================================
    def render_slide_1_cover(self, post):
        accent = GRADE_ACCENTS.get(post["grade"], BRAND_ACCENT)
        img = Image.new("RGB", (self.W, self.H), CANVAS_BG)
        draw = ImageDraw.Draw(img)
        self._draw_base_frame(draw, accent)

        # Top Branding Banner
        logo = self._get_circular_logo(94)
        if logo:
            self._paste_rgba(img, logo, 72, 62)
        draw.text((184, 72), BRAND_NAME, fill=INK, font=self._font("title_bold", 28))
        draw.text((184, 110), BRAND_HANDLE, fill=accent, font=self._font("body_bold", 24))

        f_tag = self._font("body_bold", 22)
        slide_txt = "1 / 4"
        sb = draw.textbbox((0, 0), slide_txt, font=f_tag)
        s_pw = (sb[2] - sb[0]) + 36
        self._draw_pill(draw, self.W - 72 - s_pw, 80, slide_txt, f_tag, CARD_BG, fg_color=INK, pad_x=18, pad_y=10, outline=SLATE_BORDER)

        # Grade & Maarif Theme Ribbon centered
        ribbon_txt = f"{post['grade_label']}  •  TÜRKİYE YÜZYILI MAARİF MODELİ"
        f_rib = self._font("body_bold", 22)
        rb = draw.textbbox((0, 0), ribbon_txt, font=f_rib)
        r_pw = (rb[2] - rb[0]) + 56
        self._draw_pill(draw, (self.W - r_pw) // 2, 196, ribbon_txt, f_rib, accent, fg_color="#FFFFFF", pad_x=28, pad_y=12, radius=24)

        sub_meta = f"{post['theme']}   |   {post['outcome_code']}"
        f_meta = self._font("body_bold", 22)
        mb = draw.textbbox((0, 0), sub_meta, font=f_meta)
        draw.text(((self.W - (mb[2] - mb[0])) // 2, 258), sub_meta, fill=MUTED_INK, font=f_meta)

        # Hero Topic Title
        topic_disp = self._prettify_prose(post["topic"], role="title")
        font_h, title_lines, lh_h, tot_h = self._fit_wrapped(
            draw, topic_disp, "serif_bold", start_size=58, min_size=40, max_w=910, max_h=210, line_gap=10
        )
        curr_y = 310 + max(0, (190 - tot_h) // 2)
        for line in title_lines:
            lb = draw.textbbox((0, 0), line, font=font_h)
            draw.text(((self.W - (lb[2] - lb[0])) // 2, curr_y), line, fill=INK, font=font_h)
            curr_y += lh_h

        # Crisp Geometric Divider Bar
        div_y = 522
        draw.line([160, div_y, self.W // 2 - 28, div_y], fill=SLATE_BORDER, width=2)
        draw.rounded_rectangle([self.W // 2 - 18, div_y - 4, self.W // 2 + 18, div_y + 4], radius=4, fill=accent)
        draw.line([self.W // 2 + 28, div_y, self.W - 160, div_y], fill=SLATE_BORDER, width=2)

        # Hook Insight Card
        hx, hw, hy, hh = 72, self.W - 144, 556, 200
        self._draw_card(draw, (hx, hy, hx + hw, hy + hh), radius=18, fill=CARD_BG, outline=SLATE_BORDER, width=2)
        draw.rounded_rectangle([hx, hy, hx + 12, hy + hh], radius=6, fill=accent)
        self._draw_pill(draw, hx + 34, hy + 20, "NEDEN ÖNEMLİ?", self._font("body_bold", 19), accent, fg_color="#FFFFFF", pad_x=16, pad_y=6, radius=10)

        f_hook, hook_lines, lh_hk, _ = self._fit_wrapped(
            draw, self._prettify_prose(post["hook"]), "body", start_size=29, min_size=22, max_w=hw - 72, max_h=118, line_gap=7
        )
        ky = hy + 72
        for line in hook_lines:
            draw.text((hx + 34, ky), line, fill=BODY_INK, font=f_hook)
            ky += lh_hk

        # Showcase Formula Card
        fx, fw, fy, fh = 72, self.W - 144, 782, 240
        self._draw_card(draw, (fx, fy, fx + fw, fy + fh), radius=18, fill=CARD_BG, outline=TINT_BORDER, width=2)
        form0 = post["formulas"][0]
        ftag = f"GÜNÜN KRİTİK FORMÜLÜ  •  {form0['title'].upper()}"
        f_ftag = self._font("body_bold", 20)
        fb = draw.textbbox((0, 0), ftag, font=f_ftag)
        draw.text(((self.W - (fb[2] - fb[0])) // 2, fy + 20), ftag, fill=accent, font=f_ftag)
        draw.line([fx + 60, fy + 56, fx + fw - 60, fy + 56], fill=TINT_BORDER, width=1)

        # Inner cool sky-blue well for high contrast
        draw.rounded_rectangle([fx + 28, fy + 70, fx + fw - 28, fy + fh - 22], radius=14, fill=TINT_BG, outline=TINT_BORDER, width=2)
        m_img = self._render_mathtext(form0["latex"], max_w=fw - 100, max_h=124, color=INK, fontsize=22)
        if m_img:
            mx = fx + (fw - m_img.width) // 2
            my = fy + 70 + ((fh - 92) - m_img.height) // 2
            self._paste_rgba(img, m_img, mx, my)

        # Bottom Preview Roadmap Pills
        roadmap = [("2", "Konu Özeti & Formüller"), ("3", "Örnek / Kavram Tuzağı"), ("4", "Sıra Sende")]
        f_rm = self._font("body_bold", 20)
        gap = 16
        pill_widths = []
        for num, lbl in roadmap:
            txt = f"{num}. {lbl}"
            tb = draw.textbbox((0, 0), txt, font=f_rm)
            pill_widths.append((txt, (tb[2] - tb[0]) + 34))
        total_rm_w = sum(pw for _, pw in pill_widths) + gap * (len(pill_widths) - 1)
        rx = (self.W - total_rm_w) // 2
        ry = 1054
        for txt, pw in pill_widths:
            draw.rounded_rectangle([rx, ry, rx + pw, ry + 54], radius=14, fill=CARD_BG, outline=SLATE_BORDER, width=2)
            tb = draw.textbbox((0, 0), txt, font=f_rm)
            draw.text((rx + (pw - (tb[2] - tb[0])) // 2, ry + 14), txt, fill=BODY_INK, font=f_rm)
            rx += pw + gap

        # Save encouragement line
        f_save = self._font("body_bold", 22)
        stxt = "Sınav öncesi hızlı tekrar için bu seriyi KAYDET!"
        sb2 = draw.textbbox((0, 0), stxt, font=f_save)
        draw.text(((self.W - (sb2[2] - sb2[0])) // 2, 1148), stxt, fill=MUTED_INK, font=f_save)

        self._draw_footer(draw, "Kaydır  ->  Konu Özeti & Formüller", accent)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_1.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 2: KONU ÖZETİ & KRİTİK FORMÜLLER
    # =========================================================================
    def render_slide_2_summary(self, post):
        accent = GRADE_ACCENTS.get(post["grade"], BRAND_ACCENT)
        img = Image.new("RGB", (self.W, self.H), CANVAS_BG)
        draw = ImageDraw.Draw(img)
        self._draw_base_frame(draw, accent)
        curr_y = self._draw_compact_header(img, draw, post, slide_num=2)

        # Header Block
        f_sec = self._font("body_bold", 21)
        draw.text((64, curr_y), f"KONU ÖZETİ & KRİTİK FORMÜLLER  •  {post['outcome_code']}", fill=accent, font=f_sec)
        curr_y += 38

        f_sub, sub_lines, lh_sub, tot_sub = self._fit_wrapped(
            draw, self._prettify_prose(post["topic"], role="title"), "serif_bold", start_size=34, min_size=26, max_w=self.W - 128, max_h=88, line_gap=4
        )
        for line in sub_lines:
            draw.text((64, curr_y), line, fill=INK, font=f_sub)
            curr_y += lh_sub
        curr_y += 12

        # 3 Summary Points cleanly stacked inside y .. 786
        cx, cw = 64, self.W - 128
        summary_budget_bottom = 796
        card_gap = 14
        slot_h = (summary_budget_bottom - curr_y - card_gap * 2) // 3

        for idx, pt in enumerate(post["summary_points"][:3], start=1):
            cy = curr_y + (idx - 1) * (slot_h + card_gap)
            self._draw_card(draw, (cx, cy, cx + cw, cy + slot_h), radius=16, fill=CARD_BG, outline=SLATE_BORDER, width=2)
            # Number badge circle
            bx, by, br = cx + 22, cy + 20, 22
            draw.ellipse([bx, by, bx + 2 * br, by + 2 * br], fill=accent)
            nb = draw.textbbox((0, 0), str(idx), font=self._font("title_bold", 24))
            draw.text((bx + br - (nb[2] - nb[0]) // 2, by + 9), str(idx), fill="#FFFFFF", font=self._font("title_bold", 24))

            tx = cx + 82
            draw.text((tx, cy + 16), self._prettify_prose(pt["title"], role="title"), fill=INK, font=self._font("title_bold", 25))
            f_b, b_lines, lh_b, _ = self._fit_wrapped(
                draw, self._prettify_prose(pt["body"]), "body", start_size=24, min_size=19, max_w=cw - 104, max_h=slot_h - 62, line_gap=4
            )
            by_txt = cy + 52
            for line in b_lines:
                draw.text((tx, by_txt), line, fill=BODY_INK, font=f_b)
                by_txt += lh_b

        # Formulas Container (y = 812 .. 1218)
        fy_top = 812
        self._draw_pill(draw, 64, fy_top, "KRİTİK FORMÜLLER (SS AL / KAYDET)", self._font("body_bold", 20), INK, fg_color="#FFFFFF", pad_x=18, pad_y=7, radius=12)

        f_list = post["formulas"][:2]
        f_top = fy_top + 48
        f_bottom = 1218
        f_gap = 16
        f_slot_h = (f_bottom - f_top - f_gap * (len(f_list) - 1)) // max(1, len(f_list))

        for i, fm in enumerate(f_list):
            y0 = f_top + i * (f_slot_h + f_gap)
            self._draw_card(draw, (cx, y0, cx + cw, y0 + f_slot_h), radius=16, fill=CARD_BG, outline=TINT_BORDER, width=2)
            draw.rounded_rectangle([cx + 16, y0 + 12, cx + cw - 16, y0 + f_slot_h - 12], radius=12, fill=TINT_BG, outline=TINT_BORDER, width=1)
            f_ftitle = self._font("body_bold", 21)
            draw.text((cx + 32, y0 + 20), fm["title"], fill=BRAND_ACCENT, font=f_ftitle)

            m_img = self._render_mathtext(fm["latex"], max_w=cw - 84, max_h=f_slot_h - 70, color=INK, fontsize=21)
            if m_img:
                mx = cx + (cw - m_img.width) // 2
                my = y0 + 50 + ((f_slot_h - 62) - m_img.height) // 2
                self._paste_rgba(img, m_img, mx, my)

        self._draw_footer(draw, "Kaydır  ->  Örnek Çözüm / Kavram Tuzağı", accent)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_2.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 3: ÖRNEK ÇÖZÜM VEYA KAVRAM TUZAĞI
    # =========================================================================
    def render_slide_3_example_or_trap(self, post):
        accent = GRADE_ACCENTS.get(post["grade"], BRAND_ACCENT)
        img = Image.new("RGB", (self.W, self.H), CANVAS_BG)
        draw = ImageDraw.Draw(img)
        self._draw_base_frame(draw, accent)
        curr_y = self._draw_compact_header(img, draw, post, slide_num=3)

        et = post["example_or_trap"]
        is_trap = et.get("mode", "example") == "trap"
        mode_color = "#DC2626" if is_trap else accent
        mode_badge = "SINAV / KAVRAM TUZAĞI" if is_trap else "ADIM ADIM ÖRNEK ÇÖZÜM"

        self._draw_pill(draw, 64, curr_y, mode_badge, self._font("body_bold", 21), mode_color, fg_color="#FFFFFF", pad_x=20, pad_y=8, radius=14)
        curr_y += 54

        f_et, et_lines, lh_et, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["title"], role="title"), "serif_bold", start_size=36, min_size=26, max_w=self.W - 128, max_h=92, line_gap=4
        )
        for line in et_lines:
            draw.text((64, curr_y), line, fill=INK, font=f_et)
            curr_y += lh_et
        curr_y += 14

        cx, cw = 64, self.W - 128

        # CARD 1: Problem or Misconception Prompt
        c1_h = 336
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + c1_h), radius=18, fill=CARD_BG, outline=SLATE_BORDER, width=2)
        draw.rounded_rectangle([cx, curr_y, cx + 10, curr_y + c1_h], radius=5, fill=mode_color)
        lbl1 = "YANILGI / DİKKAT!" if is_trap else "ÖRNEK SORU"
        self._draw_pill(draw, cx + 28, curr_y + 18, lbl1, self._font("body_bold", 19), "#FEF2F2" if is_trap else TINT_BG, fg_color=mode_color, pad_x=16, pad_y=6, radius=10, outline="#FECACA" if is_trap else TINT_BORDER)

        has_p_latex = bool(et.get("prompt_latex"))
        text_max_h = 128 if has_p_latex else 230
        f_p, p_lines, lh_p, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["prompt"]), "body", start_size=26, min_size=21, max_w=cw - 64, max_h=text_max_h, line_gap=5
        )
        py = curr_y + 68
        for line in p_lines:
            draw.text((cx + 28, py), line, fill=BODY_INK, font=f_p)
            py += lh_p

        if has_p_latex:
            well_y = curr_y + 196
            well_h = c1_h - 214
            draw.rounded_rectangle([cx + 28, well_y, cx + cw - 24, well_y + well_h], radius=12, fill="#FFF7F7" if is_trap else TINT_BG, outline="#FECACA" if is_trap else TINT_BORDER, width=2)
            p_img = self._render_mathtext(et["prompt_latex"], max_w=cw - 96, max_h=well_h - 20, color=INK, fontsize=20)
            if p_img:
                self._paste_rgba(img, p_img, cx + (cw - p_img.width) // 2, well_y + (well_h - p_img.height) // 2)

        curr_y += c1_h + 18

        # CARD 2: Müfit Hoca Solution / Clarification
        c2_h = 394
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + c2_h), radius=18, fill=CARD_BG, outline=SLATE_BORDER, width=2)
        draw.rounded_rectangle([cx, curr_y, cx + 10, curr_y + c2_h], radius=5, fill="#059669")
        self._draw_pill(draw, cx + 28, curr_y + 18, "DOĞRU YAKLAŞIM & ÇÖZÜM", self._font("body_bold", 19), "#059669", fg_color="#FFFFFF", pad_x=16, pad_y=6, radius=10)

        has_s_latex = bool(et.get("solution_latex"))
        s_text_max_h = 164 if has_s_latex else 280
        f_s, s_lines, lh_s, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["solution"]), "body", start_size=26, min_size=20, max_w=cw - 64, max_h=s_text_max_h, line_gap=5
        )
        sy = curr_y + 68
        for line in s_lines:
            draw.text((cx + 28, sy), line, fill=BODY_INK, font=f_s)
            sy += lh_s

        if has_s_latex:
            well_y = curr_y + 240
            well_h = c2_h - 258
            draw.rounded_rectangle([cx + 28, well_y, cx + cw - 24, well_y + well_h], radius=12, fill="#ECFDF5", outline="#A7F3D0", width=2)
            s_img = self._render_mathtext(et["solution_latex"], max_w=cw - 96, max_h=well_h - 20, color="#065F46", fontsize=20)
            if s_img:
                self._paste_rgba(img, s_img, cx + (cw - s_img.width) // 2, well_y + (well_h - s_img.height) // 2)

        curr_y += c2_h + 18

        # CARD 3: Midnight Navy Altın Kural Strip
        tk_bottom = 1218
        tk_h = max(116, tk_bottom - curr_y)
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + tk_h), radius=16, fill=INK, outline=accent, width=2)
        f_tk, tk_lines, lh_tk, tot_tk = self._fit_wrapped(
            draw, self._prettify_prose(et["takeaway"]), "body_bold", start_size=24, min_size=19, max_w=cw - 56, max_h=tk_h - 54, line_gap=4
        )
        block_start = curr_y + max(16, (tk_h - (36 + tot_tk)) // 2)
        draw.text((cx + 28, block_start), "ALTIN KURAL", fill="#38BDF8", font=self._font("title_bold", 21))
        ty = block_start + 34
        for line in tk_lines:
            draw.text((cx + 28, ty), line, fill="#F8FAFC", font=f_tk)
            ty += lh_tk

        self._draw_footer(draw, "Kaydır  ->  Sıra Sende (Mini Test)", accent)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_3.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 4: SIRA SENDE & ETKİLEŞİM
    # =========================================================================
    def _split_question_choices(self, prompt_text):
        """Separates stem from inline 'A) ... B) ...' options for clean visual rendering."""
        match = re.search(r"\s+(A\)\s+.*)$", prompt_text)
        if not match:
            return prompt_text.strip(), []
        stem = prompt_text[: match.start()].strip()
        raw_opts = match.group(1).strip()
        parts = re.split(r"\s{2,}|(?=\b[A-D]\)\s)", raw_opts)
        choices = [p.strip() for p in parts if p.strip()]
        return stem, choices

    def render_slide_4_question(self, post):
        accent = GRADE_ACCENTS.get(post["grade"], BRAND_ACCENT)
        img = Image.new("RGB", (self.W, self.H), CANVAS_BG)
        draw = ImageDraw.Draw(img)
        self._draw_base_frame(draw, accent)
        curr_y = self._draw_compact_header(img, draw, post, slide_num=4)

        q = post["question"]

        # Hero Challenge Ribbon
        rib_txt = "SIRA SENDE  •  KENDİNİ DENE & YORUMA YAZ"
        f_rib = self._font("body_bold", 22)
        rb = draw.textbbox((0, 0), rib_txt, font=f_rib)
        r_pw = (rb[2] - rb[0]) + 52
        self._draw_pill(draw, (self.W - r_pw) // 2, curr_y + 6, rib_txt, f_rib, accent, fg_color="#FFFFFF", pad_x=26, pad_y=11, radius=22)

        sub_txt = self._prettify_prose(post["topic"], role="title")
        f_sub = self._font("title_bold", 26)
        sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        if (sb[2] - sb[0]) > self.W - 140:
            f_sub = self._font("title_bold", 22)
            sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        draw.text(((self.W - (sb[2] - sb[0])) // 2, curr_y + 64), sub_txt, fill=MUTED_INK, font=f_sub)
        curr_y += 110

        # Main Question Card
        cx, cw = 64, self.W - 128
        q_card_h = 490
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + q_card_h), radius=20, fill=CARD_BG, outline=accent, width=3)

        stem, choices = self._split_question_choices(q["prompt"])
        stem = self._prettify_prose(stem)
        choices = [self._prettify_prose(c) for c in choices]
        has_q_latex = bool(q.get("prompt_latex"))

        qy = curr_y + 28
        if has_q_latex:
            well_h = 136
            draw.rounded_rectangle([cx + 28, qy, cx + cw - 28, qy + well_h], radius=14, fill=TINT_BG, outline=TINT_BORDER, width=2)
            q_img = self._render_mathtext(q["prompt_latex"], max_w=cw - 104, max_h=well_h - 24, color=INK, fontsize=22)
            if q_img:
                self._paste_rgba(img, q_img, cx + (cw - q_img.width) // 2, qy + (well_h - q_img.height) // 2)
            qy += well_h + 26

        stem_slot_bottom = (curr_y + q_card_h - (142 if len(choices) == 4 else 88)) if choices else (curr_y + q_card_h - 30)
        stem_max_h = max(90, stem_slot_bottom - qy - 16)
        f_st, st_lines, lh_st, tot_st = self._fit_wrapped(
            draw, stem, "body_bold", start_size=28, min_size=22, max_w=cw - 72, max_h=stem_max_h, line_gap=6
        )
        # Center stem vertically inside its available space between well & options!
        sy = qy + max(0, (stem_max_h - tot_st) // 2)
        for line in st_lines:
            draw.text((cx + 36, sy), line, fill=INK, font=f_st)
            sy += lh_st

        # Render Option Pills neatly in balanced grid/row (3 cols for 3 options, 2x2 for 4 options)
        if choices:
            n_ch = len(choices[:4])
            cols = 3 if n_ch == 3 else (2 if n_ch == 2 or n_ch == 4 else 1)
            rows = (n_ch + cols - 1) // cols
            opt_h = 54
            row_gap = 12
            qy_opts = curr_y + q_card_h - 28 - (rows * opt_h + (rows - 1) * row_gap)
            col_gap = 16
            opt_w = (cw - 72 - col_gap * (cols - 1)) // cols
            f_opt = self._font("body_bold", 21)
            for size_try in (21, 19, 17):
                f_try = self._font("body_bold", size_try)
                if all((draw.textbbox((0, 0), ch, font=f_try)[2] - draw.textbbox((0, 0), ch, font=f_try)[0]) <= opt_w - 24 for ch in choices[:4]):
                    f_opt = f_try
                    break
            for idx, ch in enumerate(choices[:4]):
                row = idx // cols
                col = idx % cols
                ox = cx + 36 + col * (opt_w + col_gap)
                oy = qy_opts + row * (opt_h + row_gap)
                draw.rounded_rectangle([ox, oy, ox + opt_w, oy + opt_h], radius=12, fill="#F8FAFC", outline=SLATE_BORDER, width=2)
                cb = draw.textbbox((0, 0), ch, font=f_opt)
                draw.text((ox + 16, oy + (opt_h - (cb[3] - cb[1])) // 2 - cb[1] // 2), ch, fill=BODY_INK, font=f_opt)

        curr_y += q_card_h + 22

        # Hint Box
        hint_h = 132
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + hint_h), radius=16, fill=TINT_BG, outline=TINT_BORDER, width=2)
        draw.text((cx + 28, curr_y + 16), "MÜFİT HOCA'DAN İPUCU", fill=BRAND_ACCENT, font=self._font("title_bold", 20))
        f_hi, hi_lines, lh_hi, _ = self._fit_wrapped(
            draw, self._prettify_prose(q["hint"]), "body", start_size=24, min_size=19, max_w=cw - 56, max_h=hint_h - 54, line_gap=4
        )
        hy = curr_y + 48
        for line in hi_lines:
            draw.text((cx + 28, hy), line, fill=BODY_INK, font=f_hi)
            hy += lh_hi
        curr_y += hint_h + 20

        # Engagement & Spoiler Answer Note Card
        cta_box_h = 134
        self._draw_card(draw, (cx, curr_y, cx + cw, curr_y + cta_box_h), radius=16, fill=CARD_BG, outline=SLATE_BORDER, width=2)
        n_txt = "Doğru cevabı yorumlarda tartış, tam çözüm anahtarını gönderi açıklamasında gör!"
        f_n, n_lines, lh_n, _ = self._fit_wrapped(draw, n_txt, "body_bold", start_size=22, min_size=19, max_w=cw - 60, max_h=66, line_gap=4)
        ny = curr_y + 16
        for line in n_lines:
            nb = draw.textbbox((0, 0), line, font=f_n)
            draw.text(((self.W - (nb[2] - nb[0])) // 2, ny), line, fill=INK, font=f_n)
            ny += lh_n

        # Action Pills
        actions = ["Cevabını Yorumla", "Tekrar İçin Kaydet", "Arkadaşına Gönder"]
        f_ac = self._font("body_bold", 19)
        ac_gap = 14
        ac_items = []
        for act in actions:
            ab = draw.textbbox((0, 0), act, font=f_ac)
            ac_items.append((act, (ab[2] - ab[0]) + 32))
        tot_aw = sum(w for _, w in ac_items) + ac_gap * 2
        ax = (self.W - tot_aw) // 2
        ay = curr_y + 80
        for act, pw in ac_items:
            draw.rounded_rectangle([ax, ay, ax + pw, ay + 38], radius=12, fill=accent)
            ab = draw.textbbox((0, 0), act, font=f_ac)
            draw.text((ax + (pw - (ab[2] - ab[0])) // 2, ay + 8), act, fill="#FFFFFF", font=f_ac)
            ax += pw + ac_gap

        curr_y += cta_box_h + 24

        # Closing Brand Signature centered horizontally!
        f_sig_t = self._font("title_bold", 28)
        f_sig_s = self._font("body_bold", 21)
        sig_sub = f"{BRAND_HANDLE}  •  Her Akşam 20:12 Maarif Serisi"
        tw1 = draw.textbbox((0, 0), BRAND_NAME, font=f_sig_t)[2]
        tw2 = draw.textbbox((0, 0), sig_sub, font=f_sig_s)[2]
        tot_sig_w = 84 + 18 + max(tw1, tw2)
        sig_x = (self.W - tot_sig_w) // 2
        sig_logo = self._get_circular_logo(84)
        if sig_logo:
            self._paste_rgba(img, sig_logo, sig_x, curr_y)
        draw.text((sig_x + 102, curr_y + 10), BRAND_NAME, fill=INK, font=f_sig_t)
        draw.text((sig_x + 102, curr_y + 46), sig_sub, fill=accent, font=f_sig_s)

        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_4.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    def generate_carousel(self, post):
        return [
            self.render_slide_1_cover(post),
            self.render_slide_2_summary(post),
            self.render_slide_3_example_or_trap(post),
            self.render_slide_4_question(post),
        ]

    @staticmethod
    def prettify_caption_text(text):
        s = str(text or "")
        s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥").replace("->", "→")
        s = re.sub(r"\bpi\b", "π", s)
        for p_src, p_dst in (("^2", "²"), ("^3", "³"), ("^4", "⁴"), ("^5", "⁵"), ("^6", "⁶"), ("^8", "⁸")):
            s = s.replace(p_src, p_dst)
        return s

    @staticmethod
    def build_caption(post):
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

    parser = argparse.ArgumentParser(description="Generate Maarif 4-slide Instagram Carousel images")
    parser.add_argument("--post-num", type=int, nargs="+", default=[1, 2, 3, 4], help="1-based post_num list to render")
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
