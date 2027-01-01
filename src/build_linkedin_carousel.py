"""
build_linkedin_carousel.py
--------------------------
Generates an agency-grade 8-slide LinkedIn Document Carousel (1080 x 1350 px, 4:5 portrait)
for **Biryani Intelligence Studio** using 2x supersampled Pillow rendering (2160 x 2700 ->
1080 x 1350 LANCZOS) and exports:
  - linkedin_post/slides/slide_01_cover.png .. slide_08_closing.png
  - linkedin_post/Biryani_Intelligence_Studio_LinkedIn_Carousel.pdf

Uses ONLY the 6 genuine, freshly captured Power BI Desktop screenshots in
`reports/dashboard_screenshots/` and ONLY verified project metrics.
"""

from __future__ import annotations

import pathlib

import pymupdf as fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOT_DIR = ROOT / "reports" / "dashboard_screenshots"
OUT_DIR = ROOT / "linkedin_post"
SLIDES_DIR = OUT_DIR / "slides"
PDF_OUT = OUT_DIR / "Biryani_Intelligence_Studio_LinkedIn_Carousel.pdf"

SLIDES_DIR.mkdir(parents=True, exist_ok=True)

# 2x supersampling for razor-sharp typography & rounded corners
S = 2
W, H = 1080 * S, 1350 * S

# Exact Brand Palette
BG = "#151820"
RAIL = "#1B1F29"
CARD = "#242A35"
CARD_DEEP = "#1E232D"
BORDER = "#323A49"
CREAM = "#F4EFE6"
TERRA = "#D97745"
GOLD = "#D6AE69"
GREEN = "#729B82"
RED = "#C66E68"
MUTED = "#A6ABB5"
DIM = "#6F7685"

FONT_DIR = pathlib.Path(r"C:\Windows\Fonts")


def f_georgia(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if bold and italic:
        name = "georgiaz.ttf"
    elif bold:
        name = "georgiab.ttf"
    elif italic:
        name = "georgiai.ttf"
    else:
        name = "georgia.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size * S)


def f_segoe(size: float, weight: str = "regular") -> ImageFont.FreeTypeFont:
    mapping = {
        "light": "segoeuil.ttf",
        "regular": "segoeui.ttf",
        "semibold": "seguisb.ttf",
        "bold": "segoeuib.ttf",
    }
    return ImageFont.truetype(str(FONT_DIR / mapping.get(weight, "segoeui.ttf")), int(round(size * S)))


def hex_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def blend_hex(bg_hex: str, fg_hex: str, opacity: float) -> str:
    """Pre-blend fg over bg so Pillow RGB export preserves true translucency."""
    b = bg_hex.lstrip("#")
    f = fg_hex.lstrip("#")
    rgb = [
        int(round(int(b[i : i + 2], 16) * (1.0 - opacity) + int(f[i : i + 2], 16) * opacity))
        for i in (0, 2, 4)
    ]
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (W, H), hex_rgba(BG))
    # Subtle warm radial ambient glow (minimalist luxury feel)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W - 520 * S, -220 * S, W + 240 * S, 540 * S], fill=hex_rgba(TERRA, 28))
    gd.ellipse([-260 * S, H - 460 * S, 460 * S, H + 260 * S], fill=hex_rgba(GOLD, 18))
    glow = glow.filter(ImageFilter.GaussianBlur(110 * S))
    img = Image.alpha_composite(img, glow)
    return img, ImageDraw.Draw(img)


def draw_brand_emblem(d: ImageDraw.ImageDraw, x: int, y: int, size: int) -> None:
    """Minimalist geometric biryani handi + steam emblem matching powerbi/bis_logo.svg."""
    s = size
    d.rounded_rectangle(
        [x, y, x + s, y + s],
        radius=int(s * 0.24),
        fill=hex_rgba(blend_hex(BG, TERRA, 0.18)),
        outline=hex_rgba(blend_hex(BG, TERRA, 0.85)),
        width=max(2, int(s * 0.04)),
    )
    # Bowl dome
    bw = int(s * 0.56)
    bx0 = x + (s - bw) // 2
    by0 = y + int(s * 0.44)
    by1 = y + int(s * 0.86)
    d.pieslice([bx0, by0, bx0 + bw, by1], start=180, end=360, fill=hex_rgba(TERRA))
    # Rim
    rw = int(s * 0.66)
    rx0 = x + (s - rw) // 2
    ry0 = y + int(s * 0.64)
    d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + max(4, int(s * 0.08))], radius=int(s * 0.04), fill=hex_rgba(GOLD))
    # Subtle steam lines
    for frac in (0.39, 0.50, 0.61):
        sx = x + int(s * frac)
        d.line([sx, y + int(s * 0.36), sx + int(s * 0.03), y + int(s * 0.21)], fill=hex_rgba(GOLD), width=max(2, int(s * 0.04)))


def draw_header_footer(d: ImageDraw.ImageDraw, slide_num: int, total: int, badge_text: str | None = None, badge_color: str = TERRA) -> None:
    """Consistent editorial chrome for slides 2–7."""
    draw_brand_emblem(d, 64 * S, 48 * S, 40 * S)
    d.text((118 * S, 50 * S), "BIRYANI", font=f_georgia(16, bold=True), fill=hex_rgba(CREAM))
    d.text((118 * S, 72 * S), "INTELLIGENCE STUDIO", font=f_segoe(9, "semibold"), fill=hex_rgba(GOLD))

    # Right slide counter pill
    pill_txt = f"{slide_num:02d} / {total:02d}"
    d.rounded_rectangle([W - 156 * S, 50 * S, W - 64 * S, 86 * S], radius=18 * S, fill=hex_rgba(CARD), outline=hex_rgba(BORDER), width=2)
    d.text((W - 110 * S, 68 * S), pill_txt, font=f_segoe(13, "semibold"), fill=hex_rgba(CREAM), anchor="mm")

    if badge_text:
        bw = int(d.textlength(badge_text, font=f_segoe(11, "bold"))) + 36 * S
        bx = W - 170 * S - bw
        d.rounded_rectangle(
            [bx, 50 * S, bx + bw, 86 * S],
            radius=18 * S,
            fill=hex_rgba(blend_hex(BG, badge_color, 0.16)),
            outline=hex_rgba(blend_hex(BG, badge_color, 0.78)),
            width=2,
        )
        d.text((bx + bw // 2, 68 * S), badge_text, font=f_segoe(11, "bold"), fill=hex_rgba(badge_color), anchor="mm")

    # Hairline top rule
    d.line([64 * S, 108 * S, W - 64 * S, 108 * S], fill=hex_rgba(BORDER), width=2)

    # Bottom footer
    d.line([64 * S, H - 84 * S, W - 64 * S, H - 84 * S], fill=hex_rgba(BORDER), width=2)
    d.text((64 * S, H - 56 * S), "github.com/12205120/biryani-business-analytics", font=f_segoe(12, "regular"), fill=hex_rgba(MUTED), anchor="lm")
    d.text((W - 64 * S, H - 56 * S), "SWIPE  →" if slide_num < total else "END", font=f_segoe(11, "bold"), fill=hex_rgba(GOLD), anchor="rm")


def draw_wrapped(d: ImageDraw.ImageDraw, x: int, y: int, text: str, font: ImageFont.FreeTypeFont, max_w: int, fill: str, line_gap: int = 8) -> int:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    cy = y
    bbox = font.getbbox("Ag")
    lh = (bbox[3] - bbox[1]) + line_gap * S
    for ln in lines:
        d.text((x, cy), ln, font=font, fill=hex_rgba(fill))
        cy += lh
    return cy


def paste_framed_screenshot(img: Image.Image, shot_path: pathlib.Path, x: int, y: int, max_w: int, max_h: int, caption: str) -> tuple[int, int]:
    """Place a genuine Power BI screenshot inside a sleek dark SaaS window frame with drop shadow."""
    shot = Image.open(shot_path).convert("RGBA")
    bar_h = 34 * S
    inner_max_w = max_w - 8 * S
    inner_max_h = max_h - bar_h - 8 * S
    ratio = min(inner_max_w / shot.width, inner_max_h / shot.height)
    nw, nh = int(shot.width * ratio), int(shot.height * ratio)
    shot_resized = shot.resize((nw, nh), Image.Resampling.LANCZOS)

    fw = nw + 8 * S
    fh = nh + bar_h + 8 * S
    fx = x + (max_w - fw) // 2
    fy = y + (max_h - fh) // 2

    # Soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([fx + 4 * S, fy + 14 * S, fx + fw + 4 * S, fy + fh + 14 * S], radius=16 * S, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(18 * S))
    img.alpha_composite(sh)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=14 * S, fill=hex_rgba(RAIL), outline=hex_rgba(BORDER), width=3)

    # Minimal window dots + filename bar
    for idx, col in enumerate((RED, GOLD, GREEN)):
        cx = fx + (20 + idx * 18) * S
        cy = fy + bar_h // 2
        d.ellipse([cx - 5 * S, cy - 5 * S, cx + 5 * S, cy + 5 * S], fill=hex_rgba(blend_hex(RAIL, col, 0.85)))
    d.text((fx + fw // 2, fy + bar_h // 2), caption, font=f_segoe(10, "semibold"), fill=hex_rgba(MUTED), anchor="mm")

    # Mask screenshot with slight bottom rounded corners
    img.paste(shot_resized, (fx + 4 * S, fy + bar_h + 2 * S), shot_resized)
    # Re-stroke outer hairline crisp
    d.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=14 * S, outline=hex_rgba(BORDER), width=3)
    return fy + fh, fw


def draw_kpi_row(d: ImageDraw.ImageDraw, y: int, items: list[tuple[str, str, str]]) -> None:
    """Draw 3 balanced rounded KPI cards across content width (952px)."""
    gap = 20 * S
    cw = (W - 128 * S - gap * (len(items) - 1)) // len(items)
    ch = 116 * S
    for i, (label, val, accent) in enumerate(items):
        x0 = 64 * S + i * (cw + gap)
        d.rounded_rectangle([x0, y, x0 + cw, y + ch], radius=14 * S, fill=hex_rgba(CARD), outline=hex_rgba(BORDER), width=2)
        d.rounded_rectangle([x0 + 20 * S, y, x0 + cw - 20 * S, y + 5 * S], radius=2 * S, fill=hex_rgba(accent))
        d.text((x0 + 22 * S, y + 26 * S), label.upper(), font=f_segoe(10, "bold"), fill=hex_rgba(MUTED))
        d.text((x0 + 22 * S, y + 54 * S), val, font=f_segoe(28, "bold"), fill=hex_rgba(CREAM))


def draw_takeaway_box(d: ImageDraw.ImageDraw, y: int, title: str, body: str, accent: str = TERRA) -> None:
    bh = 128 * S
    d.rounded_rectangle([64 * S, y, W - 64 * S, y + bh], radius=14 * S, fill=hex_rgba(CARD_DEEP), outline=hex_rgba(BORDER), width=2)
    d.rounded_rectangle([64 * S, y + 18 * S, 70 * S, y + bh - 18 * S], radius=3 * S, fill=hex_rgba(accent))
    d.text((92 * S, y + 22 * S), title.upper(), font=f_segoe(10, "bold"), fill=hex_rgba(accent))
    draw_wrapped(d, 92 * S, y + 48 * S, body, f_segoe(15, "regular"), W - 180 * S, CREAM, line_gap=7)


def draw_tech_pills(d: ImageDraw.ImageDraw, center_y: int, pills: list[str], fill: str = CARD, border: str = GOLD) -> None:
    font = f_segoe(14, "semibold")
    gap = 14 * S
    widths = [int(d.textlength(p, font=font)) + 38 * S for p in pills]
    total_w = sum(widths) + gap * (len(pills) - 1)
    x = (W - total_w) // 2
    ph = 48 * S
    for p, pw in zip(pills, widths):
        d.rounded_rectangle([x, center_y, x + pw, center_y + ph], radius=24 * S, fill=hex_rgba(fill), outline=hex_rgba(blend_hex(BG, border, 0.78)), width=2)
        d.text((x + pw // 2, center_y + ph // 2), p, font=font, fill=hex_rgba(CREAM), anchor="mm")
        x += pw + gap


def save_slide(img: Image.Image, fname: str) -> pathlib.Path:
    final = img.resize((1080, 1350), Image.Resampling.LANCZOS).convert("RGB")
    out = SLIDES_DIR / fname
    final.save(out, format="PNG", optimize=True)
    print(f"SAVED {out.name:36s} -> 1080x1350 ({out.stat().st_size:,} bytes)")
    return out


# ---------------------------------------------------------------------------
# Build All 8 Slides
# ---------------------------------------------------------------------------
def build_slide_1() -> pathlib.Path:
    img, d = new_canvas()

    # Subtle architectural side accent line
    d.rounded_rectangle([64 * S, 96 * S, 180 * S, 102 * S], radius=3 * S, fill=hex_rgba(TERRA))
    d.text((200 * S, 99 * S), "DATA ANALYTICS PORTFOLIO PROJECT", font=f_segoe(12, "bold"), fill=hex_rgba(GOLD), anchor="lm")

    # Hero emblem
    draw_brand_emblem(d, W // 2 - 64 * S, 200 * S, 128 * S)

    # Editorial Hero Title
    d.text((W // 2, 412 * S), "BIRYANI", font=f_georgia(66, bold=True), fill=hex_rgba(CREAM), anchor="mm")
    d.text((W // 2, 496 * S), "INTELLIGENCE STUDIO", font=f_georgia(44, bold=True), fill=hex_rgba(TERRA), anchor="mm")

    # Gold hairline divider
    d.line([W // 2 - 90 * S, 558 * S, W // 2 + 90 * S, 558 * S], fill=hex_rgba(GOLD), width=4)

    # Subtitle
    d.text((W // 2, 622 * S), "Indian Market Intelligence &", font=f_segoe(25, "light"), fill=hex_rgba(CREAM), anchor="mm")
    d.text((W // 2, 662 * S), "Restaurant Sales Analytics", font=f_segoe(25, "semibold"), fill=hex_rgba(CREAM), anchor="mm")

    # Tech pills row
    draw_tech_pills(d, 748 * S, ["Python", "SQL", "MySQL", "Power BI"])

    # Credibility stats strip
    draw_kpi_row(
        d,
        878 * S,
        [
            ("Verified Real Data", "291,492 Rows", TERRA),
            ("Live Power BI Pages", "6 Dashboards", GOLD),
            ("Cross-Stack Match", "100% Exact", GREEN),
        ],
    )

    # Tiny authentic preview badge
    d.rounded_rectangle([64 * S, 1054 * S, W - 64 * S, 1146 * S], radius=14 * S, fill=hex_rgba(CARD_DEEP), outline=hex_rgba(BORDER), width=2)
    d.text((W // 2, 1086 * S), "Zero Synthetic Data  ·  India INR ₹ Snapshots & London UK GBP £ POS Sales", font=f_segoe(15, "semibold"), fill=hex_rgba(CREAM), anchor="mm")
    d.text((W // 2, 1118 * S), "4 Independent Public Datasets  ·  MySQL 8.0 (utf8mb4)  ·  47 Live DAX Measures", font=f_segoe(13, "regular"), fill=hex_rgba(MUTED), anchor="mm")

    # Footer swipe cue
    d.text((64 * S, H - 72 * S), "SHAIK RAMEEZ  ·  DATA ANALYTICS", font=f_segoe(12, "semibold"), fill=hex_rgba(MUTED))
    d.text((W - 64 * S, H - 72 * S), "SWIPE TO EXPLORE  →", font=f_segoe(12, "bold"), fill=hex_rgba(GOLD), anchor="rt")

    return save_slide(img, "slide_01_cover.png")


def build_slide_2() -> pathlib.Path:
    img, d = new_canvas()
    draw_header_footer(d, 2, 8, "OVERVIEW", GOLD)

    d.text((64 * S, 146 * S), "Project Overview", font=f_georgia(40, bold=True), fill=hex_rgba(CREAM))
    d.text((64 * S, 200 * S), "Real-world public data engineered with production discipline — zero synthetic rows.", font=f_segoe(16, "regular"), fill=hex_rgba(MUTED))

    # Business Problem & Objective cards
    cw = (W - 128 * S - 24 * S) // 2
    for i, (tag, color, heading, body) in enumerate([
        ("BUSINESS PROBLEM", TERRA, "Market Blind Spots", "Food-delivery brands need clear facts on Biryani saturation, rating gaps, menu pricing skew, and real peak demand — without relying on fake CSVs."),
        ("PROJECT OBJECTIVE", GREEN, "Verified BI Pipeline", "Build an auditable Python → SQLite → MySQL 8.0 → Power BI platform answering only what genuine public data actually supports."),
    ]):
        x0 = 64 * S + i * (cw + 24 * S)
        y0 = 258 * S
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + 206 * S], radius=14 * S, fill=hex_rgba(CARD), outline=hex_rgba(BORDER), width=2)
        d.rounded_rectangle([x0 + 22 * S, y0, x0 + cw - 22 * S, y0 + 5 * S], radius=2 * S, fill=hex_rgba(color))
        d.text((x0 + 24 * S, y0 + 28 * S), tag, font=f_segoe(10, "bold"), fill=hex_rgba(color))
        d.text((x0 + 24 * S, y0 + 52 * S), heading, font=f_georgia(20, bold=True), fill=hex_rgba(CREAM))
        draw_wrapped(d, x0 + 24 * S, y0 + 90 * S, body, f_segoe(13, "regular"), cw - 48 * S, MUTED, line_gap=6)

    # 4 Real Datasets Table Card
    dy = 496 * S
    d.rounded_rectangle([64 * S, dy, W - 64 * S, dy + 356 * S], radius=14 * S, fill=hex_rgba(CARD), outline=hex_rgba(BORDER), width=2)
    d.text((90 * S, dy + 24 * S), "4 INDEPENDENT REAL-WORLD DATASETS  (291,492 CLEANED ROWS)", font=f_segoe(11, "bold"), fill=hex_rgba(GOLD))

    ds_rows = [
        ("Swiggy India Listings", "160,621", "India · INR ₹", "Listings (NOT sales)", TERRA),
        ("Swiggy India Menus", "48,948", "BLR & AMD · INR ₹", "Menu prices (NOT sales)", TERRA),
        ("Zomato Bengaluru", "7,105", "Bengaluru · INR ₹", "Listings (NOT sales)", TERRA),
        ("UK Indian Takeaway POS", "74,818", "London, UK · GBP £", "Real POS (2015–2019)", GOLD),
    ]
    ry = dy + 72 * S
    for name, rows_cnt, scope, kind, acc in ds_rows:
        d.rounded_rectangle([90 * S, ry, W - 90 * S, ry + 56 * S], radius=10 * S, fill=hex_rgba(CARD_DEEP), outline=hex_rgba(BORDER), width=1)
        d.rounded_rectangle([90 * S, ry + 12 * S, 96 * S, ry + 44 * S], radius=3 * S, fill=hex_rgba(acc))
        d.text((114 * S, ry + 28 * S), name, font=f_segoe(14, "semibold"), fill=hex_rgba(CREAM), anchor="lm")
        d.text((430 * S, ry + 28 * S), rows_cnt, font=f_segoe(14, "bold"), fill=hex_rgba(CREAM), anchor="lm")
        d.text((575 * S, ry + 28 * S), scope, font=f_segoe(13, "regular"), fill=hex_rgba(acc), anchor="lm")
        d.text((W - 108 * S, ry + 28 * S), kind, font=f_segoe(12, "regular"), fill=hex_rgba(MUTED), anchor="rm")
        ry += 66 * S

    # Analytical Pipeline Strip
    py = 886 * S
    d.text((64 * S, py), "ANALYTICAL APPROACH & VERIFICATION", font=f_segoe(11, "bold"), fill=hex_rgba(MUTED))
    steps = [
        ("01 Audit", "ID collision &\ndup forensics", TERRA),
        ("02 Clean", "21,881 bad rows\nexcluded", GOLD),
        ("03 SQL", "MySQL 8.0 &\nSQLite 9/9 match", GREEN),
        ("04 EDA & BI", "14/14 match &\n47 DAX live", TERRA),
    ]
    sw = (W - 128 * S - 3 * 16 * S) // 4
    for i, (st, sub, col) in enumerate(steps):
        sx = 64 * S + i * (sw + 16 * S)
        d.rounded_rectangle([sx, py + 32 * S, sx + sw, py + 148 * S], radius=12 * S, fill=hex_rgba(CARD), outline=hex_rgba(BORDER), width=2)
        d.text((sx + 18 * S, py + 58 * S), st, font=f_segoe(15, "bold"), fill=hex_rgba(col))
        draw_wrapped(d, sx + 18 * S, py + 88 * S, sub.replace("\n", " "), f_segoe(12, "regular"), sw - 34 * S, MUTED, line_gap=4)

    # Scope honesty note
    draw_takeaway_box(
        d,
        1074 * S,
        "Strict Data Integrity Note",
        "INR market snapshots and GBP POS sales are never mixed. Unavailable metrics (COGS, profit, inventory, wastage, customer retention) are honestly omitted — never fabricated.",
        GREEN,
    )

    return save_slide(img, "slide_02_overview.png")


def build_dashboard_slide(
    slide_num: int,
    fname: str,
    badge: str,
    badge_col: str,
    title: str,
    subtitle: str,
    shot_file: str,
    shot_caption: str,
    kpis: list[tuple[str, str, str]],
    insight_title: str,
    insight_body: str,
    insight_color: str,
) -> pathlib.Path:
    img, d = new_canvas()
    draw_header_footer(d, slide_num, 8, badge, badge_col)

    d.text((64 * S, 146 * S), title, font=f_georgia(34, bold=True), fill=hex_rgba(CREAM))
    draw_wrapped(d, 64 * S, 198 * S, subtitle, f_segoe(15, "regular"), W - 128 * S, MUTED, line_gap=5)

    # Genuine Power BI Screenshot — THE STAR!
    paste_framed_screenshot(img, SHOT_DIR / shot_file, 64 * S, 266 * S, W - 128 * S, 610 * S, shot_caption)

    draw_kpi_row(d, 916 * S, kpis)
    draw_takeaway_box(d, 1072 * S, insight_title, insight_body, insight_color)

    return save_slide(img, fname)


def build_slide_7() -> pathlib.Path:
    """Both genuine UK Power BI screenshots stacked crisply."""
    img, d = new_canvas()
    draw_header_footer(d, 7, 8, "LONDON UK  ·  GBP £", GOLD)

    d.text((64 * S, 138 * S), "UK Sales & Biryani Product Analysis", font=f_georgia(31, bold=True), fill=hex_rgba(CREAM))
    d.text((64 * S, 182 * S), "Independent London, UK takeaway POS transactions (Sep 2015 – Aug 2019) · Separate from India/INR", font=f_segoe(13, "regular"), fill=hex_rgba(MUTED))

    # Top screenshot: UK Sales Command Center
    paste_framed_screenshot(
        img,
        SHOT_DIR / "05_uk_restaurant_sales.png",
        64 * S,
        214 * S,
        W - 128 * S,
        408 * S,
        "Page 5  ·  UK Sales Command Center  (Power BI Desktop · GBP £)",
    )

    # Bottom screenshot: Biryani Product Intel
    paste_framed_screenshot(
        img,
        SHOT_DIR / "06_uk_biryani_product_analysis.png",
        64 * S,
        636 * S,
        W - 128 * S,
        408 * S,
        "Page 6  ·  Biryani Product Intelligence  (Power BI Desktop · GBP £)",
    )

    # Compact takeaway strip at bottom
    d.rounded_rectangle([64 * S, 1068 * S, W - 64 * S, 1218 * S], radius=14 * S, fill=hex_rgba(CARD_DEEP), outline=hex_rgba(BORDER), width=2)
    d.rounded_rectangle([64 * S, 1086 * S, 70 * S, 1200 * S], radius=3 * S, fill=hex_rgba(GOLD))
    d.text((92 * S, 1088 * S), "REAL POS HIGHLIGHTS  ·  £446.52K REVENUE  ·  13,397 ORDERS  ·  £33.33 AOV", font=f_segoe(11, "bold"), fill=hex_rgba(GOLD))
    draw_wrapped(
        d,
        92 * S,
        1116 * S,
        "Weekends drive +68.5% higher daily revenue (£521.25 vs £309.38, Welch p < 0.0001), peaking at 18:00 (3,800 orders). Biryani delivers £28,463.10 (6.37% share, 2,738 units) led by Chicken & Chicken Tikka (46.2% of Biryani sales).",
        f_segoe(13.5, "regular"),
        W - 180 * S,
        CREAM,
        line_gap=6,
    )

    return save_slide(img, "slide_07_uk_sales_and_products.png")


def build_slide_8() -> pathlib.Path:
    img, d = new_canvas()

    # Subtle top bar
    d.rounded_rectangle([W // 2 - 54 * S, 118 * S, W // 2 + 54 * S, 124 * S], radius=3 * S, fill=hex_rgba(TERRA))
    draw_brand_emblem(d, W // 2 - 52 * S, 178 * S, 104 * S)

    d.text((W // 2, 372 * S), "THANK YOU", font=f_georgia(62, bold=True), fill=hex_rgba(CREAM), anchor="mm")
    d.text((W // 2, 434 * S), "for exploring this project", font=f_georgia(24, italic=True), fill=hex_rgba(GOLD), anchor="mm")

    d.line([W // 2 - 80 * S, 488 * S, W // 2 + 80 * S, 488 * S], fill=hex_rgba(BORDER), width=3)

    d.text((W // 2, 540 * S), "BIRYANI INTELLIGENCE STUDIO", font=f_segoe(15, "bold"), fill=hex_rgba(TERRA), anchor="mm")
    d.text((W // 2, 578 * S), "Indian Biryani Market Intelligence & Restaurant Sales Analytics", font=f_segoe(19, "semibold"), fill=hex_rgba(CREAM), anchor="mm")

    draw_tech_pills(d, 642 * S, ["Python", "Pandas", "MySQL 8.0", "SQLite"], CARD, TERRA)
    draw_tech_pills(d, 706 * S, ["Power BI", "DAX", "TMDL / PBIR", "Data Quality"], CARD, GOLD)

    # GitHub CTA card
    d.rounded_rectangle([104 * S, 818 * S, W - 104 * S, 956 * S], radius=18 * S, fill=hex_rgba(CARD), outline=hex_rgba(blend_hex(BG, GOLD, 0.82)), width=3)
    d.text((W // 2, 856 * S), "EXPLORE THE FULL CODE, SQL & DOCUMENTATION", font=f_segoe(11, "bold"), fill=hex_rgba(GOLD), anchor="mm")
    d.text((W // 2, 902 * S), "github.com/12205120/biryani-business-analytics", font=f_segoe(21, "bold"), fill=hex_rgba(CREAM), anchor="mm")

    # Warm invitation to connect
    d.rounded_rectangle([104 * S, 996 * S, W - 104 * S, 1140 * S], radius=16 * S, fill=hex_rgba(CARD_DEEP), outline=hex_rgba(BORDER), width=2)
    d.text((W // 2, 1038 * S), "Let’s Connect & Share Feedback", font=f_georgia(24, bold=True), fill=hex_rgba(CREAM), anchor="mm")
    d.text((W // 2, 1078 * S), "If you're a hiring manager, BI developer, or fellow analyst, I’d love your", font=f_segoe(14, "regular"), fill=hex_rgba(MUTED), anchor="mm")
    d.text((W // 2, 1104 * S), "feedback on the modeling choices, SQL optimization, and dashboard design.", font=f_segoe(14, "regular"), fill=hex_rgba(MUTED), anchor="mm")

    d.text((W // 2, H - 78 * S), "100% Genuine Public Data  ·  Zero Synthetic Records  ·  08 / 08", font=f_segoe(12, "semibold"), fill=hex_rgba(DIM), anchor="mm")

    return save_slide(img, "slide_08_closing.png")


def export_pdf(slide_paths: list[pathlib.Path]) -> None:
    doc = fitz.open()
    for sp in slide_paths:
        page = doc.new_page(width=1080, height=1350)
        page.insert_image(fitz.Rect(0, 0, 1080, 1350), filename=str(sp))
    doc.save(str(PDF_OUT), deflate=True, garbage=4)
    doc.close()
    print(f"\nPDF EXPORTED -> {PDF_OUT} ({PDF_OUT.stat().st_size / 1024 / 1024:.2f} MB, {len(slide_paths)} pages)")


def main() -> None:
    slide_paths = [
        build_slide_1(),
        build_slide_2(),
        build_dashboard_slide(
            3,
            "slide_03_india_market.png",
            "INDIA  ·  INR ₹",
            TERRA,
            "India Restaurant Market Overview",
            "Swiggy India nationwide public listing snapshot across 554 cities — listings are NOT sales transactions.",
            "01_india_market_overview.png",
            "Page 1  ·  India Market Overview  (Power BI Desktop · INR ₹)",
            [
                ("Total Listings", "160,621", TERRA),
                ("Biryani Share", "15.5%", GOLD),
                ("Avg Rating (Rated)", "3.90 / 5", GREEN),
            ],
            "Key Verified Finding",
            "Biryani-tagged venues make up 24,830 listings yet score lower than non-Biryani peers (3.77 vs 3.93 / 5, Welch p < 0.0001) despite a higher cost for two (₹309 vs ₹281). 52.0% remain unrated.",
            TERRA,
        ),
        build_dashboard_slide(
            4,
            "slide_04_city_analysis.png",
            "INDIA  ·  INR ₹",
            TERRA,
            "City & Market Analysis",
            "Biryani restaurant concentration, cost-for-two benchmarks, and sub-area breakdown across 554 Indian cities.",
            "02_city_market_analysis.png",
            "Page 2  ·  City Intelligence  (Power BI Desktop · INR ₹)",
            [
                ("Cities Covered", "554", GOLD),
                ("Hyderabad Share", "22.3%", TERRA),
                ("Median Cost / Two", "₹250", GREEN),
            ],
            "Market Opportunity Signal",
            "Among top-12 metros, Hyderabad (22.3%), Bangalore (21.9%), and Chennai (20.1%) lead Biryani density. Ahmedabad (6.9%), Jaipur (7.2%), and Delhi (10.6%) show lower listing saturation.",
            GOLD,
        ),
        build_dashboard_slide(
            5,
            "slide_05_menu_pricing.png",
            "INDIA  ·  INR ₹",
            TERRA,
            "Biryani Menu & Pricing",
            "48,948 Swiggy menu items across 350 restaurants in Bangalore & Ahmedabad — listed prices, NOT sales.",
            "03_biryani_menu_pricing.png",
            "Page 3  ·  Menu Price Intelligence  (Power BI Desktop · INR ₹)",
            [
                ("Median Biryani Price", "₹335", GREEN),
                ("Mean Biryani Price", "₹476.48", GOLD),
                ("Non-Veg vs Veg Avg", "₹517 / ₹380", RED),
            ],
            "Pricing Insight",
            "Family & handi packs (up to ₹4,049) pull the mean price 42% above the median. Always anchor single-serve menu benchmarking to the city median rather than the arithmetic average.",
            GREEN,
        ),
        build_dashboard_slide(
            6,
            "slide_06_bengaluru_intel.png",
            "INDIA  ·  INR ₹",
            TERRA,
            "Bengaluru Competitive Intelligence",
            "Zomato Bengaluru positioning: ratings, online ordering, table booking, and neighborhood concentration.",
            "04_bengaluru_competitive_intelligence.png",
            "Page 4  ·  Competitive Intelligence  (Power BI Desktop · INR ₹)",
            [
                ("Zomato Listings", "7,105", GOLD),
                ("Biryani Listings", "954 (13.4%)", TERRA),
                ("Online Ordering", "52.5%", GREEN),
            ],
            "Competitive Positioning",
            "Venues offering both online ordering & table booking average 3.91 / 5 (545 ratings, ₹828 for two) vs 3.29 / 5 (65 ratings, ₹396) with neither — correlation reflecting maturity, not causation.",
            TERRA,
        ),
        build_slide_7(),
        build_slide_8(),
    ]
    export_pdf(slide_paths)


if __name__ == "__main__":
    main()
