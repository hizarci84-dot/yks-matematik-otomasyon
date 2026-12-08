import io
import json
import os
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image, ImageDraw, ImageFilter, ImageFont


BRAND_NAME = "MÜFİT HOCA İLE MATEMATİK"
BRAND_HANDLE = "@mufithocailematematik"

# Dark Mode Obsidian Bento Grid UI + Grade Neon Accents
CANVAS_BG = "#080D1A"       # Deep obsidian midnight
GRID_LINE = "#101A30"       # Subtle dark engineering grid
CARD_BG = "#111A2E"         # Elevated bento card
CARD_ALT = "#16213A"        # Secondary elevated bento surface
WELL_BG = "#091021"         # Recessed math formula well
BORDER_DIM = "#223250"      # Hairline bento border
TEXT_MAIN = "#F8FAFC"       # Crisp slate-50 headline/math ink
TEXT_BODY = "#CBD5E1"       # High-legibility slate-300 body ink
TEXT_MUTED = "#94A3B8"      # Slate-400 metadata

NEON_GOLD = {"accent": "#FACC15", "soft": "#FEF08A", "pill_bg": "#422006", "glow": (250, 204, 21)}

GRADE_THEMES = {
    9:  NEON_GOLD,
    10: NEON_GOLD,
    11: NEON_GOLD,
    12: NEON_GOLD,
}


class MaarifCarouselGenerator:
    """Generates viral Dark-Mode Bento Grid 1080x1350 Instagram Feed Carousels for 9-12 Maarif Matematik."""

    W = 1080
    H = 1350

    def __init__(self, output_dir="dist/posts/maarif"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        self._load_fonts()
        self.logo_cache = {}

    def _load_fonts(self):
        maarif_dir = os.path.join("assets", "fonts", "maarif")
        self.font_paths = {
            "display_bold": os.path.join(maarif_dir, "Montserrat-Bold.ttf"),
            "ui_semi": os.path.join(maarif_dir, "Montserrat-SemiBold.ttf"),
            "ui_med": os.path.join(maarif_dir, "Montserrat-Medium.ttf"),
            "ui_reg": os.path.join(maarif_dir, "Montserrat-Regular.ttf"),
            "mono_bold": os.path.join(maarif_dir, "DejaVuSansMono-Bold.ttf"),
        }

    def _font(self, role, size):
        path = self.font_paths.get(role, "")
        try:
            if path and os.path.exists(path):
                return ImageFont.truetype(path, size)
        except Exception:
            pass
        for fallback in (
            os.path.join("assets", "fonts", "BodyBold.ttf"),
            "DejaVuSans.ttf",
            "arial.ttf",
        ):
            try:
                if os.path.exists(fallback):
                    return ImageFont.truetype(fallback, size)
            except Exception:
                continue
        return ImageFont.load_default()

    def _get_circular_logo(self, size, ring_color="#38BDF8"):
        key = (size, ring_color)
        if key in self.logo_cache:
            return self.logo_cache[key]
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
        ring.ellipse((1, 1, size - 2, size - 2), outline=ring_color, width=max(3, size // 24))
        self.logo_cache[key] = out
        return out

    def _prettify_prose(self, text):
        """Converts ASCII math idioms into clean Montserrat-supported Unicode glyphs."""
        s = str(text or "")
        s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥").replace("->", "→").replace("<->", "↔")
        s = re.sub(r"\bpi\b", "π", s)
        for p_src, p_dst in (("^2", "²"), ("^3", "³"), ("^4", "⁴"), ("^5", "⁵"), ("^6", "⁶"), ("^8", "⁸")):
            s = s.replace(p_src, p_dst)
        return s

    def _wrap_px(self, draw, text, font, max_w):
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

    def _fit_wrapped(self, draw, text, role, start_size, min_size, max_w, max_h, line_gap=7):
        for size in range(start_size, min_size - 1, -2):
            font = self._font(role, size)
            lines = self._wrap_px(draw, text, font, max_w)
            lh = int(size * 1.24) + line_gap
            total_h = len(lines) * lh - line_gap
            if total_h <= max_h:
                return font, lines, lh, total_h
        font = self._font(role, min_size)
        lines = self._wrap_px(draw, text, font, max_w)
        lh = int(min_size * 1.24) + line_gap
        return font, lines, lh, len(lines) * lh - line_gap

    def _render_mathtext(self, latex_str, max_w, max_h, color=TEXT_MAIN, fontsize=20, dpi=220):
        """Renders crisp sans-serif math notation on transparent buffer via matplotlib dejavusans."""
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
            math_fontfamily="dejavusans",
        )
        buf = io.BytesIO()
        canvas.print_figure(buf, format="png", facecolor="none", edgecolor="none", dpi=dpi)
        buf.seek(0)
        raw = Image.open(buf).convert("RGBA")
        bbox = raw.getbbox()
        if not bbox:
            return None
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

    def _create_bento_canvas(self, grade_theme):
        """Creates deep obsidian canvas with subtle atmospheric glow + faint engineering grid."""
        W, H = self.W, self.H
        base = Image.new("RGBA", (W, H), CANVAS_BG)

        # Atmospheric soft neon radial glow at top-right & bottom-left
        glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g_draw = ImageDraw.Draw(glow_layer)
        gr, gg, gb = grade_theme["glow"]
        g_draw.ellipse([W - 520, -240, W + 240, 480], fill=(gr, gg, gb, 42))
        g_draw.ellipse([-260, H - 420, 460, H + 260], fill=(gr, gg, gb, 28))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=90))
        base = Image.alpha_composite(base, glow_layer)

        img = base.convert("RGB")
        draw = ImageDraw.Draw(img)

        # Crisp micro engineering grid lines & intersection crosshairs
        step = 72
        for gx in range(step, W, step):
            draw.line([gx, 0, gx, H], fill=GRID_LINE, width=1)
        for gy in range(step, H, step):
            draw.line([0, gy, W, gy], fill=GRID_LINE, width=1)
        for gx in range(step, W, step * 2):
            for gy in range(step, H, step * 2):
                draw.line([gx - 3, gy, gx + 3, gy], fill="#1B2A4A", width=1)
                draw.line([gx, gy - 3, gx, gy + 3], fill="#1B2A4A", width=1)

        # Neon top/bottom accent bar
        draw.rectangle([0, 0, W, 8], fill=grade_theme["accent"])
        draw.rectangle([0, H - 8, W, H], fill=grade_theme["accent"])
        return img, draw

    def _apply_neon_halos(self, img, halo_specs, glow_radius=15, glow_width=13):
        """Composites multi-pass LED neon outer and inner glow halos around Bento cards."""
        if not halo_specs:
            return img
        rgba = img.convert("RGBA")
        outer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        inner = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(outer)
        idraw = ImageDraw.Draw(inner)
        for box, radius, rgb_col, alpha in halo_specs:
            x0, y0, x1, y1 = box
            od.rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(*rgb_col, min(255, int(alpha * 1.15))), width=glow_width)
            idraw.rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(*rgb_col, min(255, int(alpha * 1.35))), width=5)
        outer = outer.filter(ImageFilter.GaussianBlur(radius=glow_radius))
        inner = inner.filter(ImageFilter.GaussianBlur(radius=4))
        out = Image.alpha_composite(rgba, outer)
        out = Image.alpha_composite(out, inner)
        return out.convert("RGB")

    def _draw_bento_card(self, draw, box, radius=20, fill=CARD_BG, outline=BORDER_DIM, width=2):
        x0, y0, x1, y1 = box
        draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)

    def _draw_pill(self, draw, x, y, text, font, bg_color, fg_color=TEXT_MAIN, pad_x=20, pad_y=8, radius=16, outline=None):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pw = tw + 2 * pad_x
        ph = th + 2 * pad_y
        draw.rounded_rectangle([x, y, x + pw, y + ph], radius=radius, fill=bg_color, outline=outline, width=2 if outline else 0)
        draw.text((x + pad_x, y + pad_y - bbox[1] // 2), text, fill=fg_color, font=font)
        return pw, ph

    def _draw_progress_widget(self, draw, right_x, top_y, slide_num, total_slides, accent):
        """Renders segmented Bento progress dock e.g. [■ ■ □ □] 2/4."""
        f_mono = self._font("mono_bold", 19)
        lbl = f"{slide_num}/{total_slides}"
        lb = draw.textbbox((0, 0), lbl, font=f_mono)
        tw = lb[2] - lb[0]
        seg_w, seg_h, seg_gap = 18, 8, 5
        segs_w = total_slides * seg_w + (total_slides - 1) * seg_gap
        pw = 20 + segs_w + 14 + tw + 20
        ph = 44
        x0 = right_x - pw
        draw.rounded_rectangle([x0, top_y, x0 + pw, top_y + ph], radius=14, fill=CARD_BG, outline=BORDER_DIM, width=2)
        sx = x0 + 18
        sy = top_y + (ph - seg_h) // 2
        for i in range(1, total_slides + 1):
            col = accent if i <= slide_num else "#253452"
            draw.rounded_rectangle([sx, sy, sx + seg_w, sy + seg_h], radius=4, fill=col)
            sx += seg_w + seg_gap
        draw.text((sx + 10, top_y + (ph - (lb[3] - lb[1])) // 2 - lb[1] // 2), lbl, fill=TEXT_MAIN, font=f_mono)
        return x0

    def _draw_bento_header(self, img, draw, post, slide_num):
        theme = GRADE_THEMES.get(post["grade"], GRADE_THEMES[10])
        accent = theme["accent"]
        logo = self._get_circular_logo(62, ring_color=accent)
        if logo:
            self._paste_rgba(img, logo, 56, 46)
        draw.text((132, 48), BRAND_NAME, fill=TEXT_MAIN, font=self._font("display_bold", 21))
        draw.text((132, 78), BRAND_HANDLE, fill=theme["soft"], font=self._font("ui_semi", 19))

        dock_x = self._draw_progress_widget(draw, self.W - 56, 54, slide_num, 4, accent)
        f_g = self._font("mono_bold", 19)
        g_txt = post["grade_label"]
        gw = draw.textbbox((0, 0), g_txt, font=f_g)[2]
        self._draw_pill(draw, dock_x - 14 - (gw + 34), 54, g_txt, f_g, theme["pill_bg"], fg_color=theme["soft"], pad_x=17, pad_y=10, radius=14, outline=accent)

        draw.line([56, 126, self.W - 56, 126], fill=BORDER_DIM, width=1)
        return 148

    def _draw_footer(self, draw, cta_text, grade_theme):
        cta_text = self._prettify_prose(cta_text)
        f_cta = self._font("ui_semi", 21)
        bbox = draw.textbbox((0, 0), cta_text, font=f_cta)
        tw = bbox[2] - bbox[0]
        pw = tw + 64
        px = (self.W - pw) // 2
        draw.rounded_rectangle([px, 1244, px + pw, 1296], radius=22, fill=CARD_ALT, outline=grade_theme["accent"], width=2)
        draw.text(((self.W - tw) // 2, 1255), cta_text, fill=TEXT_MAIN, font=f_cta)

    # =========================================================================
    # SLIDE 1: DARK MODE BENTO COVER
    # =========================================================================
    def render_slide_1_cover(self, post):
        theme = GRADE_THEMES.get(post["grade"], NEON_GOLD)
        accent, soft, pill_bg, glow_rgb = theme["accent"], theme["soft"], theme["pill_bg"], theme["glow"]
        img, _ = self._create_bento_canvas(theme)

        hx, hw, hy, hh = 56, self.W - 112, 166, 336
        bx, bw, by, bh = 56, self.W - 112, 524, 194
        fx, fw, fy, fh = 56, self.W - 112, 740, 252
        m_gap = 18
        m_w = (self.W - 112 - m_gap * 2) // 3
        mod_y, mod_h = 1014, 134

        halos = [
            ((hx, hy, hx + hw, hy + hh), 24, glow_rgb, 170),
            ((bx, by, bx + bw, by + bh), 22, glow_rgb, 120),
            ((fx, fy, fx + fw, fy + fh), 22, glow_rgb, 155),
            ((fx + 24, fy + 64, fx + fw - 24, fy + fh - 22), 16, glow_rgb, 130),
        ]
        for idx in range(3):
            mod_x = 56 + idx * (m_w + m_gap)
            halos.append(((mod_x, mod_y, mod_x + m_w, mod_y + mod_h), 18, glow_rgb, 105))
        img = self._apply_neon_halos(img, halos)
        draw = ImageDraw.Draw(img)

        # Top Bento Identity Bar
        logo = self._get_circular_logo(86, ring_color=accent)
        if logo:
            self._paste_rgba(img, logo, 56, 48)
        draw.text((158, 54), BRAND_NAME, fill=TEXT_MAIN, font=self._font("display_bold", 25))
        draw.text((158, 90), f"{BRAND_HANDLE}  •  ANTALYA", fill=soft, font=self._font("ui_semi", 20))
        self._draw_progress_widget(draw, self.W - 56, 66, 1, 4, accent)

        # BENTO CELL 1: Hero Title Container (y = 166 .. 502)
        self._draw_bento_card(draw, (hx, hy, hx + hw, hy + hh), radius=24, fill=CARD_BG, outline=accent, width=3)

        # Grade & Outcome Badge inside Hero Card
        tag1 = f"● {post['grade_label']}  •  MAARİF MODELİ"
        pw1, _ = self._draw_pill(draw, hx + 32, hy + 28, tag1, self._font("mono_bold", 19), pill_bg, fg_color=soft, pad_x=18, pad_y=8, radius=12, outline=accent)
        tag2 = f"{post['theme']} | {post['outcome_code']}"
        tag2_x = hx + 32 + pw1 + 18
        tag2_max_w = (hx + hw - 26) - tag2_x
        f_tag2 = self._font("ui_semi", 18)
        for sz in (18, 16, 15, 14):
            ft = self._font("ui_semi", sz)
            if draw.textbbox((0, 0), tag2, font=ft)[2] <= tag2_max_w:
                f_tag2 = ft
                break
        draw.text((tag2_x, hy + 38), tag2, fill=TEXT_MUTED, font=f_tag2)

        # Huge Bold Montserrat Headline (left-aligned editorial bento hook)
        topic_disp = self._prettify_prose(post["topic"])
        f_tit, tit_lines, lh_t, tot_t = self._fit_wrapped(
            draw, topic_disp, "display_bold", start_size=52, min_size=36, max_w=hw - 68, max_h=210, line_gap=8
        )
        ty = hy + 92 + max(0, (216 - tot_t) // 2)
        for line in tit_lines:
            draw.text((hx + 34, ty), line, fill=TEXT_MAIN, font=f_tit)
            ty += lh_t

        # BENTO CELL 2: Hook / Neden Önemli Bento Box (y = 524 .. 718)
        self._draw_bento_card(draw, (bx, by, bx + bw, by + bh), radius=22, fill=CARD_ALT, outline=soft, width=2)
        draw.rounded_rectangle([bx + 18, by + 22, bx + 26, by + bh - 22], radius=4, fill=accent)
        self._draw_pill(draw, bx + 44, by + 22, "NEDEN ÖNEMLİ?", self._font("mono_bold", 18), pill_bg, fg_color=soft, pad_x=14, pad_y=6, radius=10)

        f_hk, hk_lines, lh_hk, _ = self._fit_wrapped(
            draw, self._prettify_prose(post["hook"]), "ui_med", start_size=26, min_size=20, max_w=bw - 80, max_h=108, line_gap=6
        )
        ky = by + 72
        for line in hk_lines:
            draw.text((bx + 44, ky), line, fill=TEXT_BODY, font=f_hk)
            ky += lh_hk

        # BENTO CELL 3: Glowing Math Formula Showcase (y = 740 .. 992)
        self._draw_bento_card(draw, (fx, fy, fx + fw, fy + fh), radius=22, fill=CARD_BG, outline=accent, width=2)
        form0 = post["formulas"][0]
        ftag = f"GÜNÜN KRİTİK FORMÜLÜ  //  {form0['title'].upper()}"
        draw.text((fx + 32, fy + 22), ftag, fill=soft, font=self._font("mono_bold", 19))

        draw.rounded_rectangle([fx + 24, fy + 64, fx + fw - 24, fy + fh - 22], radius=16, fill=WELL_BG, outline=soft, width=2)
        m_img = self._render_mathtext(form0["latex"], max_w=fw - 96, max_h=136, color=TEXT_MAIN, fontsize=22)
        if m_img:
            math_x = fx + (fw - m_img.width) // 2
            math_y = fy + 64 + ((fh - 86) - m_img.height) // 2
            self._paste_rgba(img, m_img, math_x, math_y)

        # BENTO ROW 4: Three Modular Preview Cards (y = 1014 .. 1148)
        modules = [
            ("02", "ÖZET & FORMÜL", "3 Adımda Kavra"),
            ("03", "TUZAK / ÖRNEK", "Altın Kuralı Gör"),
            ("04", "SIRA SENDE", "Çöz & Yorumla"),
        ]
        for idx, (num, m_tit, m_sub) in enumerate(modules):
            mod_x = 56 + idx * (m_w + m_gap)
            self._draw_bento_card(draw, (mod_x, mod_y, mod_x + m_w, mod_y + mod_h), radius=18, fill=CARD_BG, outline=accent, width=2)
            self._draw_pill(draw, mod_x + 18, mod_y + 16, num, self._font("mono_bold", 17), pill_bg, fg_color=soft, pad_x=12, pad_y=4, radius=8)
            draw.text((mod_x + 18, mod_y + 58), m_tit, fill=TEXT_MAIN, font=self._font("display_bold", 20))
            draw.text((mod_x + 18, mod_y + 90), m_sub, fill=TEXT_MUTED, font=self._font("ui_med", 18))

        # Subtle Save Tip
        f_sv = self._font("ui_semi", 20)
        sv_txt = "Sınav öncesi hızlı tekrar için bu kartları KAYDET!"
        sv_b = draw.textbbox((0, 0), sv_txt, font=f_sv)
        draw.text(((self.W - (sv_b[2] - sv_b[0])) // 2, 1184), sv_txt, fill=TEXT_MUTED, font=f_sv)

        self._draw_footer(draw, "Kaydır  ->  Konu Özeti & Formüller", theme)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_1.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 2: BENTO SUMMARY & FORMULA WELLS
    # =========================================================================
    def render_slide_2_summary(self, post):
        theme = GRADE_THEMES.get(post["grade"], NEON_GOLD)
        accent, soft, pill_bg, glow_rgb = theme["accent"], theme["soft"], theme["pill_bg"], theme["glow"]
        img, draw = self._create_bento_canvas(theme)

        # Measure header + topic height first so neon halos match exact card bounds
        curr_y = 148 + 32
        f_sub, sub_lines, lh_sub, _ = self._fit_wrapped(
            draw, self._prettify_prose(post["topic"]), "display_bold", start_size=32, min_size=24, max_w=self.W - 112, max_h=82, line_gap=4
        )
        curr_y_cards = curr_y + len(sub_lines) * lh_sub + 14

        cx, cw = 56, self.W - 112
        summary_bottom = 796
        card_gap = 14
        slot_h = (summary_bottom - curr_y_cards - card_gap * 2) // 3

        fy_top = 814
        f_list = post["formulas"][:2]
        f_top = fy_top + 48
        f_bottom = 1220
        f_gap = 16
        f_slot_h = (f_bottom - f_top - f_gap * (len(f_list) - 1)) // max(1, len(f_list))

        halos = []
        for idx in range(1, 4):
            cy = curr_y_cards + (idx - 1) * (slot_h + card_gap)
            halos.append(((cx, cy, cx + cw, cy + slot_h), 18, glow_rgb, 110))
        for i in range(len(f_list)):
            y0 = f_top + i * (f_slot_h + f_gap)
            halos.append(((cx, y0, cx + cw, y0 + f_slot_h), 18, glow_rgb, 155))
        img = self._apply_neon_halos(img, halos)
        draw = ImageDraw.Draw(img)

        top_y = self._draw_bento_header(img, draw, post, slide_num=2)
        draw.text((56, top_y), f"KONU ÖZETİ & KRİTİK FORMÜLLER  //  {post['outcome_code']}", fill=soft, font=self._font("mono_bold", 19))
        ty_sub = top_y + 32
        for line in sub_lines:
            draw.text((56, ty_sub), line, fill=TEXT_MAIN, font=f_sub)
            ty_sub += lh_sub

        for idx, pt in enumerate(post["summary_points"][:3], start=1):
            cy = curr_y_cards + (idx - 1) * (slot_h + card_gap)
            self._draw_bento_card(draw, (cx, cy, cx + cw, cy + slot_h), radius=18, fill=CARD_BG, outline=accent, width=2)
            chip_txt = f"0{idx}"
            cw_pill, _ = self._draw_pill(draw, cx + 20, cy + 18, chip_txt, self._font("mono_bold", 20), pill_bg, fg_color=soft, pad_x=14, pad_y=8, radius=10, outline=accent)

            tx = cx + 20 + cw_pill + 18
            max_tw = cw - (tx - cx) - 24
            f_ct, ct_lines, _, _ = self._fit_wrapped(
                draw, self._prettify_prose(pt["title"]), "display_bold", start_size=23, min_size=19, max_w=max_tw, max_h=34, line_gap=2
            )
            draw.text((tx, cy + 20), ct_lines[0], fill=TEXT_MAIN, font=f_ct)

            f_b, b_lines, lh_b, _ = self._fit_wrapped(
                draw, self._prettify_prose(pt["body"]), "ui_med", start_size=21, min_size=17, max_w=cw - 44, max_h=slot_h - 70, line_gap=4
            )
            by_txt = cy + 66
            for line in b_lines:
                draw.text((cx + 22, by_txt), line, fill=TEXT_BODY, font=f_b)
                by_txt += lh_b

        self._draw_pill(draw, 56, fy_top, "KRİTİK FORMÜLLER  //  KAYDET", self._font("mono_bold", 18), pill_bg, fg_color=soft, pad_x=18, pad_y=7, radius=10, outline=accent)

        for i, fm in enumerate(f_list):
            y0 = f_top + i * (f_slot_h + f_gap)
            self._draw_bento_card(draw, (cx, y0, cx + cw, y0 + f_slot_h), radius=18, fill=CARD_ALT, outline=accent, width=2)
            draw.rounded_rectangle([cx + 14, y0 + 12, cx + cw - 14, y0 + f_slot_h - 12], radius=14, fill=WELL_BG, outline=soft, width=1)
            draw.text((cx + 30, y0 + 18), fm["title"], fill=soft, font=self._font("ui_semi", 19))

            m_img = self._render_mathtext(fm["latex"], max_w=cw - 84, max_h=f_slot_h - 68, color=TEXT_MAIN, fontsize=21)
            if m_img:
                mx = cx + (cw - m_img.width) // 2
                my = y0 + 48 + ((f_slot_h - 60) - m_img.height) // 2
                self._paste_rgba(img, m_img, mx, my)

        self._draw_footer(draw, "Kaydır  ->  Örnek Çözüm / Kavram Tuzağı", theme)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_2.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 3: BENTO DIAGNOSTIC (TRAP OR WORKED EXAMPLE)
    # =========================================================================
    def render_slide_3_example_or_trap(self, post):
        theme = GRADE_THEMES.get(post["grade"], NEON_GOLD)
        accent, soft, glow_rgb = theme["accent"], theme["soft"], theme["glow"]
        img, draw = self._create_bento_canvas(theme)

        et = post["example_or_trap"]
        is_trap = et.get("mode", "example") == "trap"
        mode_color = "#F43F5E" if is_trap else accent
        mode_glow = (244, 63, 94) if is_trap else glow_rgb
        mode_pill_bg = "#4C0519" if is_trap else theme["pill_bg"]
        mode_fg = "#FECDD3" if is_trap else soft
        mode_badge = "● SINAV / KAVRAM TUZAĞI" if is_trap else "● ADIM ADIM ÖRNEK ÇÖZÜM"

        f_et, et_lines, lh_et, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["title"]), "display_bold", start_size=33, min_size=24, max_w=self.W - 112, max_h=86, line_gap=4
        )
        cx, cw = 56, self.W - 112
        c1_y = 148 + 52 + len(et_lines) * lh_et + 14
        c1_h = 336
        c2_y = c1_y + c1_h + 18
        c2_h = 394
        c3_y = c2_y + c2_h + 18
        tk_h = max(116, 1220 - c3_y)

        halos = [
            ((cx, c1_y, cx + cw, c1_y + c1_h), 20, mode_glow, 145),
            ((cx, c2_y, cx + cw, c2_y + c2_h), 20, (16, 185, 129), 150),
            ((cx, c3_y, cx + cw, c3_y + tk_h), 18, glow_rgb, 165),
        ]
        img = self._apply_neon_halos(img, halos)
        draw = ImageDraw.Draw(img)

        curr_y = self._draw_bento_header(img, draw, post, slide_num=3)
        self._draw_pill(draw, 56, curr_y, mode_badge, self._font("mono_bold", 19), mode_pill_bg, fg_color=mode_fg, pad_x=18, pad_y=8, radius=12, outline=mode_color)
        curr_y += 52
        for line in et_lines:
            draw.text((56, curr_y), line, fill=TEXT_MAIN, font=f_et)
            curr_y += lh_et
        curr_y += 14

        # BENTO CARD 1: Alert / Prompt Container
        c1_h = 336
        c1_bg = "#1A1220" if is_trap else CARD_BG
        c1_well = "#120B17" if is_trap else WELL_BG
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + c1_h), radius=20, fill=c1_bg, outline=mode_color, width=2)
        lbl1 = "YANILGI / DİKKAT!" if is_trap else "ÖRNEK SORU"
        self._draw_pill(draw, cx + 26, curr_y + 18, lbl1, self._font("mono_bold", 18), mode_pill_bg, fg_color=mode_fg, pad_x=14, pad_y=6, radius=9)

        has_p_latex = bool(et.get("prompt_latex"))
        f_p, p_lines, lh_p, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["prompt"]), "ui_med", start_size=23, min_size=18, max_w=cw - 56, max_h=126 if has_p_latex else 230, line_gap=5
        )
        py = curr_y + 68
        for line in p_lines:
            draw.text((cx + 26, py), line, fill=TEXT_BODY, font=f_p)
            py += lh_p

        if has_p_latex:
            well_y = curr_y + 196
            well_h = c1_h - 214
            draw.rounded_rectangle([cx + 24, well_y, cx + cw - 24, well_y + well_h], radius=14, fill=c1_well, outline=BORDER_DIM, width=1)
            p_img = self._render_mathtext(et["prompt_latex"], max_w=cw - 92, max_h=well_h - 20, color=TEXT_MAIN, fontsize=20)
            if p_img:
                self._paste_rgba(img, p_img, cx + (cw - p_img.width) // 2, well_y + (well_h - p_img.height) // 2)

        curr_y += c1_h + 18

        # BENTO CARD 2: Emerald Solution Glass
        c2_h = 394
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + c2_h), radius=20, fill="#0B1F1D", outline="#10B981", width=2)
        self._draw_pill(draw, cx + 26, curr_y + 18, "✓ DOĞRU YAKLAŞIM & ÇÖZÜM", self._font("mono_bold", 18), "#064E3B", fg_color="#A7F3D0", pad_x=14, pad_y=6, radius=9)

        has_s_latex = bool(et.get("solution_latex"))
        f_s, s_lines, lh_s, _ = self._fit_wrapped(
            draw, self._prettify_prose(et["solution"]), "ui_med", start_size=23, min_size=18, max_w=cw - 56, max_h=160 if has_s_latex else 270, line_gap=5
        )
        sy = curr_y + 68
        for line in s_lines:
            draw.text((cx + 26, sy), line, fill="#E2E8F0", font=f_s)
            sy += lh_s

        if has_s_latex:
            well_y = curr_y + 240
            well_h = c2_h - 258
            draw.rounded_rectangle([cx + 24, well_y, cx + cw - 24, well_y + well_h], radius=14, fill="#061614", outline="#059669", width=1)
            s_img = self._render_mathtext(et["solution_latex"], max_w=cw - 92, max_h=well_h - 20, color="#6EE7B7", fontsize=20)
            if s_img:
                self._paste_rgba(img, s_img, cx + (cw - s_img.width) // 2, well_y + (well_h - s_img.height) // 2)

        curr_y += c2_h + 18

        # BENTO CARD 3: High-Impact Altın Kural Strip
        tk_bottom = 1220
        tk_h = max(116, tk_bottom - curr_y)
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + tk_h), radius=18, fill=CARD_ALT, outline=accent, width=2)
        draw.rounded_rectangle([cx + 18, curr_y + 18, cx + 26, curr_y + tk_h - 18], radius=4, fill=accent)
        f_tk, tk_lines, lh_tk, tot_tk = self._fit_wrapped(
            draw, self._prettify_prose(et["takeaway"]), "ui_semi", start_size=22, min_size=18, max_w=cw - 72, max_h=tk_h - 52, line_gap=4
        )
        block_start = curr_y + max(16, (tk_h - (34 + tot_tk)) // 2)
        draw.text((cx + 42, block_start), "ALTIN KURAL //", fill=soft, font=self._font("mono_bold", 19))
        ty = block_start + 32
        for line in tk_lines:
            draw.text((cx + 42, ty), line, fill=TEXT_MAIN, font=f_tk)
            ty += lh_tk

        self._draw_footer(draw, "Kaydır  ->  Sıra Sende (Mini Test)", theme)
        out_path = os.path.join(self.output_dir, f"post_{post['post_num']:03d}_slide_3.jpg")
        img.save(out_path, quality=94, optimize=True)
        return out_path

    # =========================================================================
    # SLIDE 4: INTERACTIVE QUIZ BENTO WIDGET & CTA
    # =========================================================================
    def _split_question_choices(self, prompt_text):
        match = re.search(r"\s+(A\)\s+.*)$", prompt_text)
        if not match:
            return prompt_text.strip(), []
        stem = prompt_text[: match.start()].strip()
        raw_opts = match.group(1).strip()
        parts = re.split(r"\s{2,}|(?=\b[A-D]\)\s)", raw_opts)
        choices = [p.strip() for p in parts if p.strip()]
        return stem, choices

    def render_slide_4_question(self, post):
        theme = GRADE_THEMES.get(post["grade"], NEON_GOLD)
        accent, soft, pill_bg, glow_rgb = theme["accent"], theme["soft"], theme["pill_bg"], theme["glow"]
        img, _ = self._create_bento_canvas(theme)

        cx, cw = 56, self.W - 112
        q_y = 148 + 108
        q_card_h = 490
        hint_y = q_y + q_card_h + 20
        hint_h = 132
        cta_y = hint_y + hint_h + 18
        cta_box_h = 136

        halos = [
            ((cx, q_y, cx + cw, q_y + q_card_h), 22, glow_rgb, 170),
            ((cx, hint_y, cx + cw, hint_y + hint_h), 18, glow_rgb, 115),
            ((cx, cta_y, cx + cw, cta_y + cta_box_h), 18, glow_rgb, 130),
        ]
        img = self._apply_neon_halos(img, halos)
        draw = ImageDraw.Draw(img)
        curr_y = self._draw_bento_header(img, draw, post, slide_num=4)

        q = post["question"]

        # Quiz Status Pill & Topic Subtitle
        rib_txt = "● SIRA SENDE  •  ÇÖZ & YORUMA YAZ"
        f_rib = self._font("mono_bold", 20)
        rb = draw.textbbox((0, 0), rib_txt, font=f_rib)
        r_pw = (rb[2] - rb[0]) + 48
        self._draw_pill(draw, (self.W - r_pw) // 2, curr_y + 4, rib_txt, f_rib, pill_bg, fg_color=soft, pad_x=24, pad_y=10, radius=18, outline=accent)

        sub_txt = self._prettify_prose(post["topic"])
        f_sub = self._font("display_bold", 24)
        sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        if (sb[2] - sb[0]) > self.W - 120:
            f_sub = self._font("display_bold", 20)
            sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
        draw.text(((self.W - (sb[2] - sb[0])) // 2, curr_y + 62), sub_txt, fill=TEXT_BODY, font=f_sub)
        curr_y += 108

        # Main Quiz Bento Card
        cx, cw = 56, self.W - 112
        q_card_h = 490
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + q_card_h), radius=22, fill=CARD_BG, outline=accent, width=2)

        stem, choices = self._split_question_choices(q["prompt"])
        stem = self._prettify_prose(stem)
        choices = [self._prettify_prose(c) for c in choices]
        has_q_latex = bool(q.get("prompt_latex"))

        qy = curr_y + 26
        if has_q_latex:
            well_h = 136
            draw.rounded_rectangle([cx + 26, qy, cx + cw - 26, qy + well_h], radius=16, fill=WELL_BG, outline=BORDER_DIM, width=2)
            q_img = self._render_mathtext(q["prompt_latex"], max_w=cw - 104, max_h=well_h - 24, color=TEXT_MAIN, fontsize=22)
            if q_img:
                self._paste_rgba(img, q_img, cx + (cw - q_img.width) // 2, qy + (well_h - q_img.height) // 2)
            qy += well_h + 24

        stem_slot_bottom = (curr_y + q_card_h - (144 if len(choices) == 4 else 88)) if choices else (curr_y + q_card_h - 28)
        stem_max_h = max(90, stem_slot_bottom - qy - 14)
        f_st, st_lines, lh_st, tot_st = self._fit_wrapped(
            draw, stem, "display_bold", start_size=26, min_size=20, max_w=cw - 68, max_h=stem_max_h, line_gap=6
        )
        sy = qy + max(0, (stem_max_h - tot_st) // 2)
        for line in st_lines:
            draw.text((cx + 34, sy), line, fill=TEXT_MAIN, font=f_st)
            sy += lh_st

        # App-Style Interactive Option Pills
        if choices:
            n_ch = len(choices[:4])
            cols = 3 if n_ch == 3 else (2 if n_ch in (2, 4) else 1)
            rows = (n_ch + cols - 1) // cols
            opt_h = 56
            row_gap = 12
            qy_opts = curr_y + q_card_h - 26 - (rows * opt_h + (rows - 1) * row_gap)
            col_gap = 14
            opt_w = (cw - 68 - col_gap * (cols - 1)) // cols
            f_opt = self._font("ui_semi", 20)
            for size_try in (20, 18, 16):
                f_try = self._font("ui_semi", size_try)
                if all((draw.textbbox((0, 0), ch, font=f_try)[2] - draw.textbbox((0, 0), ch, font=f_try)[0]) <= opt_w - 28 for ch in choices[:4]):
                    f_opt = f_try
                    break
            for idx, ch in enumerate(choices[:4]):
                row = idx // cols
                col = idx % cols
                ox = cx + 34 + col * (opt_w + col_gap)
                oy = qy_opts + row * (opt_h + row_gap)
                draw.rounded_rectangle([ox, oy, ox + opt_w, oy + opt_h], radius=14, fill=CARD_ALT, outline=BORDER_DIM, width=2)
                cb = draw.textbbox((0, 0), ch, font=f_opt)
                draw.text((ox + 18, oy + (opt_h - (cb[3] - cb[1])) // 2 - cb[1] // 2), ch, fill=TEXT_MAIN, font=f_opt)

        curr_y += q_card_h + 20

        # Hint Bento Widget
        hint_h = 132
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + hint_h), radius=18, fill=CARD_ALT, outline=soft, width=2)
        draw.text((cx + 26, curr_y + 18), "İPUCU //", fill=soft, font=self._font("mono_bold", 18))
        f_hi, hi_lines, lh_hi, _ = self._fit_wrapped(
            draw, self._prettify_prose(q["hint"]), "ui_med", start_size=21, min_size=17, max_w=cw - 52, max_h=hint_h - 54, line_gap=4
        )
        hy = curr_y + 48
        for line in hi_lines:
            draw.text((cx + 26, hy), line, fill=TEXT_BODY, font=f_hi)
            hy += lh_hi
        curr_y += hint_h + 18

        # Action Dock Bento Card
        cta_box_h = 136
        self._draw_bento_card(draw, (cx, curr_y, cx + cw, curr_y + cta_box_h), radius=18, fill=CARD_BG, outline=accent, width=2)
        n_txt = "Doğru cevabı yorumlarda tartış, tam çözüm anahtarını gönderi açıklamasında gör!"
        f_n, n_lines, lh_n, _ = self._fit_wrapped(draw, n_txt, "ui_semi", start_size=20, min_size=17, max_w=cw - 56, max_h=64, line_gap=4)
        ny = curr_y + 16
        for line in n_lines:
            nb = draw.textbbox((0, 0), line, font=f_n)
            draw.text(((self.W - (nb[2] - nb[0])) // 2, ny), line, fill=TEXT_MAIN, font=f_n)
            ny += lh_n

        actions = ["Yorumla", "Kaydet", "Arkadaşına Gönder"]
        f_ac = self._font("mono_bold", 18)
        ac_gap = 14
        ac_items = []
        for act in actions:
            ab = draw.textbbox((0, 0), act, font=f_ac)
            ac_items.append((act, (ab[2] - ab[0]) + 34))
        tot_aw = sum(w for _, w in ac_items) + ac_gap * 2
        ax = (self.W - tot_aw) // 2
        ay = curr_y + 78
        for act, pw in ac_items:
            draw.rounded_rectangle([ax, ay, ax + pw, ay + 40], radius=12, fill=pill_bg, outline=accent, width=2)
            ab = draw.textbbox((0, 0), act, font=f_ac)
            draw.text((ax + (pw - (ab[2] - ab[0])) // 2, ay + 9), act, fill=soft, font=f_ac)
            ax += pw + ac_gap

        curr_y += cta_box_h + 24

        # Closing Centered Bento Footer Signature
        f_sig_t = self._font("display_bold", 25)
        f_sig_s = self._font("ui_semi", 19)
        sig_sub = f"{BRAND_HANDLE}  •  Antalya  •  Her Akşam 20:12"
        tw1 = draw.textbbox((0, 0), BRAND_NAME, font=f_sig_t)[2]
        tw2 = draw.textbbox((0, 0), sig_sub, font=f_sig_s)[2]
        tot_sig_w = 82 + 18 + max(tw1, tw2)
        sig_x = (self.W - tot_sig_w) // 2
        sig_logo = self._get_circular_logo(82, ring_color=accent)
        if sig_logo:
            self._paste_rgba(img, sig_logo, sig_x, curr_y)
        draw.text((sig_x + 100, curr_y + 10), BRAND_NAME, fill=TEXT_MAIN, font=f_sig_t)
        draw.text((sig_x + 100, curr_y + 44), sig_sub, fill=soft, font=f_sig_s)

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
        s = s.replace("!=", "≠").replace("<=", "≤").replace(">=", "≥").replace("->", "→").replace("<->", "↔")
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

    parser = argparse.ArgumentParser(description="Generate Maarif 4-slide Dark Bento Instagram Carousel images")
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
