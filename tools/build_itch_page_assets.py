#!/usr/bin/env python3
"""
Generator for itch.io page graphics in the "Twilight Glass & Hydrangea" style
of The Brightest Neon - Semitone Resonance (v0.8.23-stable).

Uses real in-game theme assets from game/gui/theme/, game/gui/main_menu/, and
game/fonts/ at 2x supersampling (LANCZOS downsample).

Outputs 10 PNG files to tools/output/itch_twilight/ (or --output-dir), and
optionally copies them to source_assets/promo/itch_twilight/ (--sync-promo).
"""

import argparse
import math
import random
import shutil
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parent / "output" / "itch_twilight"
PROMO_SYNC_DIR = REPO_ROOT / "source_assets" / "promo" / "itch_twilight"

FONT_DIR = REPO_ROOT / "game" / "fonts"
THEME_DIR = REPO_ROOT / "game" / "gui" / "theme"
MENU_DIR = REPO_ROOT / "game" / "gui" / "main_menu"

FONT_DISPLAY_BOLD = FONT_DIR / "Philosopher-Bold.ttf"
FONT_DISPLAY_REG = FONT_DIR / "Philosopher-Regular.ttf"
FONT_BODY_BOLD = FONT_DIR / "Manrope-Bold.ttf"
FONT_BODY_SEMIBOLD = FONT_DIR / "Manrope-SemiBold.ttf"
FONT_BODY_REG = FONT_DIR / "Manrope-Regular.ttf"

ASSET_CORNER_TL = THEME_DIR / "hydrangea_corner_tl.png"
ASSET_CORNER_TR = THEME_DIR / "hydrangea_corner_tr.png"
ASSET_CORNER_BR = THEME_DIR / "hydrangea_corner_br.png"
ASSET_CREST = THEME_DIR / "hydrangea_divider_crest.png"
ASSET_LOGO = MENU_DIR / "logo3.avif"
ASSET_BG1 = MENU_DIR / "background-1.avif"

SCALE = 2

# Design tokens from game/modules/ui-theme/ui_theme.rpy
COL_MIDNIGHT = (7, 16, 34)        # #071022
COL_INNER = (13, 25, 48)          # #0D1930
COL_GLASS_TOP = (28, 54, 97)      # #1C3661
COL_GLASS_MID = (20, 41, 78)      # #14294E
COL_GLASS_BOT = (13, 28, 58)      # #0D1C3A
COL_CTA_TOP = (38, 79, 140)       # #264F8C
COL_CTA_BOT = (22, 49, 94)        # #16315E
COL_BORDER_ICE = (154, 209, 250)  # #9AD1FA
COL_BORDER_SOFT = (92, 135, 190)  # #5C87BE
COL_ACCENT_ICE = (156, 213, 255)  # #9CD5FF
COL_ACCENT_HYD = (116, 177, 253)  # #74B1FD
COL_ACCENT_PERI = (130, 156, 249) # #829CF9
COL_TEXT_PRIMARY = (242, 247, 255)# #F2F7FF
COL_TEXT_SECOND = (196, 216, 242) # #C4D8F2
COL_TEXT_MUTED = (138, 168, 206)  # #8AA8CE

# Status pill palettes
COL_OK_TEXT = (110, 231, 183)     # #6EE7B7
COL_OK_BG = (19, 58, 60)          # #133A3C
COL_NEW_TEXT = (156, 213, 255)    # #9CD5FF
COL_NEW_BG = (22, 53, 97)         # #163561
COL_WARN_TEXT = (252, 211, 77)    # #FCD34D
COL_WARN_BG = (56, 43, 18)        # #382B12


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_font(path: Path, size_1x: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), int(round(size_1x * SCALE)))


def chamfer_poly(
    x1: float, y1: float, x2: float, y2: float, cut: float, wing: float = 0.0
) -> List[Tuple[float, float]]:
    """Build a chamfered octagon polygon, optionally with subtle side wing points."""
    mid_y = (y1 + y2) * 0.5
    pts = [
        (x1 + cut, y1),
        (x2 - cut, y1),
        (x2, y1 + cut),
    ]
    if wing > 0:
        pts.extend([
            (x2, mid_y - cut * 0.55),
            (x2 + wing, mid_y),
            (x2, mid_y + cut * 0.55),
        ])
    pts.extend([
        (x2, y2 - cut),
        (x2 - cut, y2),
        (x1 + cut, y2),
        (x1, y2 - cut),
    ])
    if wing > 0:
        pts.extend([
            (x1, mid_y + cut * 0.55),
            (x1 - wing, mid_y),
            (x1, mid_y - cut * 0.55),
        ])
    pts.append((x1, y1 + cut))
    return pts


def vertical_gradient_rgba(
    w: int,
    h: int,
    stops: List[Tuple[float, Tuple[int, int, int, int]]],
) -> Image.Image:
    """Create a smooth vertical RGBA gradient matching the given stops."""
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = ImageDraw.Draw(grad)
    for y in range(h):
        t = y / max(1, h - 1)
        col = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                col = tuple(int(round(c0[k] + (c1[k] - c0[k]) * u)) for k in range(4))
                break
        px.line([(0, y), (w, y)], fill=col)
    return grad


def draw_diamond(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    fill: Tuple[int, int, int, int],
    outline: Optional[Tuple[int, int, int, int]] = None,
    width: int = 1,
) -> None:
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    draw.polygon(pts, fill=fill)
    if outline is not None:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def draw_tapered_line(
    layer: Image.Image,
    x1: float,
    x2: float,
    cy: float,
    thickness: float,
    rgb: Tuple[int, int, int],
    alpha_left: int,
    alpha_right: int,
    fade_in_frac: float = 0.0,
) -> None:
    """Draw a smooth anti-aliased horizontal gradient line without thickness steps."""
    ix1, ix2 = int(round(min(x1, x2))), int(round(max(x1, x2)))
    span = max(1, ix2 - ix1)
    hh = max(1, int(round(thickness * 0.5)))
    strip_h = hh * 2 + 3
    strip = Image.new("RGBA", (span + 1, strip_h), (0, 0, 0, 0))
    px = strip.load()
    mid = strip_h * 0.5
    half_t = max(0.8, thickness * 0.5)
    for i in range(span + 1):
        t = i / span
        a = alpha_left + (alpha_right - alpha_left) * t
        if fade_in_frac > 0.0 and t < fade_in_frac:
            a *= t / fade_in_frac
        if a <= 0.5:
            continue
        for y in range(strip_h):
            dist = abs((y + 0.5) - mid)
            cov = max(0.0, min(1.0, (half_t + 0.65 - dist) / 1.15))
            if cov > 0.0:
                px[i, y] = (rgb[0], rgb[1], rgb[2], int(round(a * cov)))
    layer.alpha_composite(strip, (ix1, int(round(cy - mid))))


def measure_tracked_text(
    text: str, font: ImageFont.FreeTypeFont, tracking: float
) -> Tuple[float, float, float]:
    """Return (total_width, top_offset, height) for letter-spaced text."""
    if not text:
        return 0.0, 0.0, 0.0
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    total_w = 0.0
    min_y = 1e9
    max_y = -1e9
    for idx, ch in enumerate(text):
        adv = font.getlength(ch)
        bb = dummy.textbbox((0, 0), ch, font=font)
        min_y = min(min_y, bb[1])
        max_y = max(max_y, bb[3])
        total_w += adv + (tracking if idx < len(text) - 1 else 0.0)
    return total_w, min_y, max(1.0, max_y - min_y)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    cx: float,
    cy: float,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    tracking: float = 0.0,
    anchor: str = "center",
) -> Tuple[float, float, float, float]:
    """Draw tracked text centered vertically at cy. anchor: 'center' | 'left' | 'right'."""
    total_w, min_y, h = measure_tracked_text(text, font, tracking)
    if anchor == "center":
        x = cx - total_w * 0.5
    elif anchor == "right":
        x = cx - total_w
    else:
        x = cx
    y = cy - (min_y + h * 0.5)
    start_x = x
    for idx, ch in enumerate(text):
        draw.text((x, y), ch, font=font, fill=fill)
        x += font.getlength(ch) + (tracking if idx < len(text) - 1 else 0.0)
    return (start_x, cy - h * 0.5, start_x + total_w, cy + h * 0.5)


def draw_glow_tracked_text(
    canvas: Image.Image,
    text: str,
    cx: float,
    cy: float,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    glow_rgba: Tuple[int, int, int, int],
    tracking: float = 0.0,
    glow_radius_1x: float = 4.0,
    shadow_offset_1x: float = 1.5,
) -> None:
    """Draw tracked text with soft drop shadow and ice/blue glow."""
    w, h = canvas.size
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    draw_tracked_text(
        sd, text, cx, cy + shadow_offset_1x * SCALE, font, (4, 10, 24, 210), tracking
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=2.5 * SCALE))
    canvas.alpha_composite(shadow)

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    draw_tracked_text(gd, text, cx, cy, font, glow_rgba, tracking)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=glow_radius_1x * SCALE))
    canvas.alpha_composite(glow)

    fg = ImageDraw.Draw(canvas)
    draw_tracked_text(fg, text, cx, cy, font, fill, tracking)


def scale_with_alpha(path: Path, max_w: int, max_h: int, alpha_mul: float = 1.0) -> Image.Image:
    """Load RGBA PNG, fit within (max_w, max_h), preserve aspect ratio, adjust alpha."""
    im = Image.open(path).convert("RGBA")
    ratio = min(max_w / im.width, max_h / im.height)
    nw = max(1, int(round(im.width * ratio)))
    nh = max(1, int(round(im.height * ratio)))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if alpha_mul < 0.999:
        r, g, b, a = im.split()
        a = a.point(lambda v: int(round(v * alpha_mul)))
        im = Image.merge("RGBA", (r, g, b, a))
    return im


def add_bokeh_inside_mask(
    canvas: Image.Image,
    mask: Image.Image,
    bounds: Tuple[float, float, float, float],
    rng: random.Random,
    count: int = 18,
    alpha_range: Tuple[int, int] = (10, 26),
    radius_1x: Tuple[float, float] = (8.0, 26.0),
) -> None:
    """Add soft twilight bokeh orbs clipped cleanly to a mask."""
    x1, y1, x2, y2 = bounds
    w, h = canvas.size
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    palette = [
        (116, 177, 253),
        (156, 213, 255),
        (130, 156, 249),
    ]
    for _ in range(count):
        bx = rng.uniform(x1, x2)
        by = rng.uniform(y1, y2)
        br = rng.uniform(radius_1x[0] * SCALE, radius_1x[1] * SCALE)
        c = rng.choice(palette)
        a = rng.randint(alpha_range[0], alpha_range[1])
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=(c[0], c[1], c[2], a))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=6.0 * SCALE))
    clipped = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    clipped.paste(bokeh, (0, 0), mask)
    canvas.alpha_composite(clipped)


def draw_glass_plaque(
    canvas: Image.Image,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    cut_1x: float,
    wing_1x: float,
    grad_stops: List[Tuple[float, Tuple[int, int, int, int]]],
    rng: random.Random,
    border_alpha: int = 235,
    inner_alpha: int = 125,
    bokeh_count: int = 18,
    glow_color: Tuple[int, int, int, int] = (74, 134, 238, 70),
) -> Image.Image:
    """Render a Twilight Glass chamfered plaque with shadow, glow, bokeh, and filigree rim."""
    w, h = canvas.size
    cut = cut_1x * SCALE
    wing = wing_1x * SCALE
    outer = chamfer_poly(x1, y1, x2, y2, cut, wing)
    inset = 5.0 * SCALE
    inner = chamfer_poly(
        x1 + inset, y1 + inset, x2 - inset, y2 - inset, max(2.0, cut - inset * 0.6), max(0.0, wing * 0.45)
    )

    # Outer soft ambient glow / shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon(outer, fill=glow_color)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=8.0 * SCALE))
    canvas.alpha_composite(shadow)

    # Fill gradient clipped to outer polygon
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(outer, fill=255)
    grad = vertical_gradient_rgba(w, h, grad_stops)
    fill_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fill_layer.paste(grad, (0, 0), mask)
    canvas.alpha_composite(fill_layer)

    # Subtle internal bokeh orbs
    add_bokeh_inside_mask(canvas, mask, (x1, y1, x2, y2), rng, count=bokeh_count)

    # Top glass specular sheen (delicate icy strip near top edge)
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh_h = max(4, int((y2 - y1) * 0.42))
    sh_grad = vertical_gradient_rgba(
        w, sh_h, [(0.0, (190, 226, 255, 28)), (1.0, (190, 226, 255, 0))]
    )
    sheen.paste(sh_grad, (0, int(y1)))
    sheen_clipped = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sheen_clipped.paste(sheen, (0, 0), mask)
    canvas.alpha_composite(sheen_clipped)

    # Double filigree rim
    rim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.line(outer + [outer[0]], fill=(*COL_BORDER_ICE, border_alpha), width=int(2.2 * SCALE), joint="curve")
    rd.line(inner + [inner[0]], fill=(210, 232, 255, inner_alpha), width=max(1, int(1.0 * SCALE)), joint="curve")

    # Side wing diamonds
    if wing > 0:
        mid_y = (y1 + y2) * 0.5
        dr = 4.2 * SCALE
        for dx in (x1 - wing - 1.0 * SCALE, x2 + wing + 1.0 * SCALE):
            draw_diamond(
                rd,
                dx,
                mid_y,
                dr,
                fill=(205, 232, 255, 235),
                outline=(*COL_ACCENT_HYD, 255),
                width=max(1, int(1.0 * SCALE)),
            )

    canvas.alpha_composite(rim)
    return mask


def finalize(canvas: Image.Image, target_w: int, target_h: int, mode: str = "RGBA") -> Image.Image:
    out = canvas.resize((target_w, target_h), Image.Resampling.LANCZOS)
    if mode == "RGB":
        bg = Image.new("RGB", (target_w, target_h), COL_MIDNIGHT)
        bg.paste(out, (0, 0), out.split()[3] if out.mode == "RGBA" else None)
        return bg
    return out


# ---------------------------------------------------------------------------
# Asset Builders
# ---------------------------------------------------------------------------

def build_header_twilight(rng: random.Random) -> Image.Image:
    """1236x420 header banner matching the new moonlit Twilight Glass main menu."""
    tw, th = 1236, 420
    w, h = tw * SCALE, th * SCALE
    canvas = Image.new("RGBA", (w, h), (*COL_MIDNIGHT, 255))

    # Background art crop focused on the moonlit tree & twilight sky
    bg = Image.open(ASSET_BG1).convert("RGB")
    target_ar = w / h
    crop_w = bg.width
    crop_h = int(round(crop_w / target_ar))
    if crop_h > bg.height:
        crop_h = bg.height
        crop_w = int(round(crop_h * target_ar))
    left = (bg.width - crop_w) // 2
    # Slightly upper-middle framing to showcase glowing canopy and horizon
    top = max(0, min(bg.height - crop_h, int((bg.height - crop_h) * 0.42)))
    bg_crop = bg.crop((left, top, left + crop_w, top + crop_h)).resize((w, h), Image.Resampling.LANCZOS)
    # Soft atmospheric blur on edges/overall so logo reads with crystal clarity
    bg_soft = bg_crop.filter(ImageFilter.GaussianBlur(radius=1.4 * SCALE)).convert("RGBA")

    # Deep midnight sapphire wash over art (lighter in center so moonlit tree glows through)
    tint = Image.new("RGBA", (w, h), (7, 16, 36, 92))
    bg_soft = Image.alpha_composite(bg_soft, tint)

    # Smooth horizontal + radial vignette melting edges into #071022 (zero white corners!)
    vig_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig_layer)
    for x in range(0, w, 2):
        nx = abs((x / max(1, w - 1)) * 2.0 - 1.0)
        edge = max(0.0, (nx - 0.38) / 0.62)
        a = int(round(232 * (edge ** 1.45)))
        vd.line([(x, 0), (x, h)], fill=(*COL_MIDNIGHT, a), width=2)
    for y in range(0, h, 2):
        ny = abs((y / max(1, h - 1)) * 2.0 - 1.0)
        edge = max(0.0, (ny - 0.46) / 0.54)
        a = int(round(190 * (edge ** 1.55)))
        vd.line([(0, y), (w, y)], fill=(*COL_MIDNIGHT, a), width=2)
    bg_soft = Image.alpha_composite(bg_soft, vig_layer)

    # Full-bleed background composited cleanly
    canvas.alpha_composite(bg_soft)

    # Subtle glowing bokeh particles along the darker left & right flanks
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(44):
        side = rng.choice(["left", "right", "any"])
        if side == "left":
            bx = rng.uniform(0.03 * w, 0.35 * w)
        elif side == "right":
            bx = rng.uniform(0.65 * w, 0.97 * w)
        else:
            bx = rng.uniform(0.05 * w, 0.95 * w)
        by = rng.uniform(0.08 * h, 0.92 * h)
        br = rng.uniform(6 * SCALE, 30 * SCALE)
        col = rng.choice([COL_ACCENT_ICE, COL_ACCENT_HYD, COL_ACCENT_PERI])
        alpha = rng.randint(14, 34)
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=(*col, alpha))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(radius=7 * SCALE))
    canvas.alpha_composite(bokeh)

    # Chamfered Twilight Glass filigree frame inset 14px
    pad = 14 * SCALE
    outer = chamfer_poly(pad, pad, w - pad, h - pad, cut=24 * SCALE)
    inner = chamfer_poly(pad + 6 * SCALE, pad + 6 * SCALE, w - pad - 6 * SCALE, h - pad - 6 * SCALE, cut=19 * SCALE)
    frame_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame_layer)
    fd.line(outer + [outer[0]], fill=(*COL_BORDER_ICE, 178), width=int(2.0 * SCALE), joint="curve")
    fd.line(inner + [inner[0]], fill=(210, 232, 255, 86), width=max(1, int(1.0 * SCALE)), joint="curve")
    # Small diamonds centered on left/right frame edges
    for dx in (pad, w - pad):
        draw_diamond(fd, dx, h * 0.5, 4.5 * SCALE, fill=(*COL_ACCENT_ICE, 220))
    canvas.alpha_composite(frame_layer)

    # Hydrangea corners (top-left & top-right, delicately tucked inside frame)
    htl = scale_with_alpha(ASSET_CORNER_TL, 158 * SCALE, 158 * SCALE, alpha_mul=0.92)
    htr = scale_with_alpha(ASSET_CORNER_TR, 158 * SCALE, 158 * SCALE, alpha_mul=0.92)
    canvas.alpha_composite(htl, (4 * SCALE, 4 * SCALE))
    canvas.alpha_composite(htr, (w - htr.width - 4 * SCALE, 4 * SCALE))

    # Central dark sapphire halo to ensure crisp contrast under logo3.avif
    halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((w * 0.20, h * 0.08, w * 0.80, h * 0.90), fill=(6, 15, 34, 155))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=42 * SCALE))
    canvas.alpha_composite(halo)

    # Official main-menu logo3.avif centered above subtitle
    logo = scale_with_alpha(ASSET_LOGO, 540 * SCALE, 265 * SCALE, alpha_mul=1.0)
    lx = (w - logo.width) // 2
    ly = int(42 * SCALE)
    # Soft ice halo behind logo
    l_alpha = logo.split()[3]
    l_glow = Image.new("RGBA", logo.size, (*COL_ACCENT_HYD, 0))
    l_glow.putalpha(l_alpha.point(lambda v: int(v * 0.38)))
    l_glow = l_glow.filter(ImageFilter.GaussianBlur(radius=14 * SCALE))
    canvas.alpha_composite(l_glow, (lx, ly))
    canvas.alpha_composite(logo, (lx, ly))

    # Tapered hairline rule under logo
    rule_y = int(328 * SCALE)
    rule_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mid_x = w * 0.5
    draw_tapered_line(rule_layer, mid_x - 310 * SCALE, mid_x, rule_y, 2.0 * SCALE, COL_ACCENT_ICE, 0, 210)
    draw_tapered_line(rule_layer, mid_x, mid_x + 310 * SCALE, rule_y, 2.0 * SCALE, COL_ACCENT_ICE, 210, 0)
    rd = ImageDraw.Draw(rule_layer)
    draw_diamond(rd, mid_x, rule_y, 4.0 * SCALE, fill=(*COL_TEXT_PRIMARY, 240))
    canvas.alpha_composite(rule_layer)

    # Crisp tracked subtitle
    sub_font = load_font(FONT_BODY_SEMIBOLD, 17)
    subtitle = "SCI-FI MYSTERY VISUAL NOVEL  •  VOLUME I & CHAPTER 5 AVAILABLE"
    draw_glow_tracked_text(
        canvas,
        subtitle,
        cx=mid_x,
        cy=366 * SCALE,
        font=sub_font,
        fill=(*COL_TEXT_SECOND, 255),
        glow_rgba=(*COL_ACCENT_HYD, 110),
        tracking=2.6 * SCALE,
        glow_radius_1x=3.5,
        shadow_offset_1x=1.2,
    )

    return finalize(canvas, tw, th, mode="RGB")


def build_bg_tile_twilight(rng: random.Random) -> Image.Image:
    """512x512 seamless mathematically wrapping twilight background tile."""
    size = 512
    w = h = size * SCALE
    canvas = Image.new("RGBA", (w, h), (*COL_MIDNIGHT, 255))

    def wrap_offsets():
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                yield ox, oy

    # Layer 1: very soft deep-blue tonal clouds
    clouds = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clouds)
    cloud_cols = [(11, 24, 50), (14, 31, 62), (18, 34, 68)]
    for _ in range(10):
        cx = rng.uniform(0, w)
        cy = rng.uniform(0, h)
        r = rng.uniform(75 * SCALE, 155 * SCALE)
        col = rng.choice(cloud_cols)
        alpha = rng.randint(36, 62)
        for ox, oy in wrap_offsets():
            cd.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r), fill=(*col, alpha))
    # Periodic Gaussian blur by tiling temporarily 3x3
    clouds_big = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    for tx in range(3):
        for ty in range(3):
            clouds_big.paste(clouds, (tx * w, ty * h))
    clouds_big = clouds_big.filter(ImageFilter.GaussianBlur(radius=38 * SCALE))
    clouds_tile = clouds_big.crop((w, h, w * 2, h * 2))
    canvas.alpha_composite(clouds_tile)

    # Layer 2: sparse gentle bokeh orbs (wrapped seamlessly)
    bokeh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(18):
        cx = rng.uniform(0, w)
        cy = rng.uniform(0, h)
        r = rng.uniform(10 * SCALE, 28 * SCALE)
        col = rng.choice([COL_ACCENT_HYD, COL_ACCENT_ICE, COL_ACCENT_PERI])
        alpha = rng.randint(8, 17)
        for ox, oy in wrap_offsets():
            bd.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r), fill=(*col, alpha))
    bokeh_big = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    for tx in range(3):
        for ty in range(3):
            bokeh_big.paste(bokeh, (tx * w, ty * h))
    bokeh_big = bokeh_big.filter(ImageFilter.GaussianBlur(radius=7 * SCALE))
    canvas.alpha_composite(bokeh_big.crop((w, h, w * 2, h * 2)))

    # Layer 3: tiny frosted ice starlight pinpoints (low-key, calm)
    stars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(62):
        cx = rng.uniform(2, w - 2)
        cy = rng.uniform(2, h - 2)
        r = rng.uniform(0.9 * SCALE, 2.2 * SCALE)
        alpha = rng.randint(14, 34)
        col = rng.choice([COL_ACCENT_ICE, COL_ACCENT_HYD, COL_TEXT_PRIMARY])
        for ox, oy in wrap_offsets():
            if -r <= cx + ox <= w + r and -r <= cy + oy <= h + r:
                sd.ellipse((cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r), fill=(*col, alpha))
    canvas.alpha_composite(stars)

    return finalize(canvas, size, size, mode="RGB")


def build_divider_hydrangea() -> Image.Image:
    """960x56 compact divider using the real in-game hydrangea_divider_crest.png."""
    tw, th = 960, 56
    w, h = tw * SCALE, th * SCALE
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mid_x = w * 0.5
    mid_y = h * 0.5

    crest = scale_with_alpha(ASSET_CREST, 220 * SCALE, 50 * SCALE, alpha_mul=1.0)
    cx_left = mid_x - crest.width * 0.42
    cx_right = mid_x + crest.width * 0.42

    # Smooth luminous ice lines fading cleanly into the crest scrolls
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_tapered_line(lines, 36 * SCALE, cx_left, mid_y, 2.0 * SCALE, COL_ACCENT_ICE, 0, 185)
    draw_tapered_line(lines, cx_right, (tw - 36) * SCALE, mid_y, 2.0 * SCALE, COL_ACCENT_ICE, 185, 0)
    ld = ImageDraw.Draw(lines)
    for dx in (210 * SCALE, (tw - 210) * SCALE):
        draw_diamond(ld, dx, mid_y, 3.6 * SCALE, fill=(*COL_ACCENT_ICE, 215))
    canvas.alpha_composite(lines)

    # Center hydrangea crest on top
    canvas.alpha_composite(crest, (int(round(mid_x - crest.width * 0.5)), int(round(mid_y - crest.height * 0.5))))

    return finalize(canvas, tw, th, mode="RGBA")


def build_banner_download(rng: random.Random) -> Image.Image:
    """960x128 prominent glass CTA button for #download anchor."""
    tw, th = 960, 128
    w, h = tw * SCALE, th * SCALE
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pw, ph = 640 * SCALE, 88 * SCALE
    x1 = (w - pw) * 0.5
    y1 = (h - ph) * 0.5
    x2 = x1 + pw
    y2 = y1 + ph
    mid_x = w * 0.5
    mid_y = h * 0.5

    # Wing lines flanking the CTA plaque
    wings = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_tapered_line(wings, 28 * SCALE, x1 - 14 * SCALE, mid_y, 2.4 * SCALE, COL_ACCENT_ICE, 0, 215)
    draw_tapered_line(wings, x2 + 14 * SCALE, w - 28 * SCALE, mid_y, 2.4 * SCALE, COL_ACCENT_ICE, 215, 0)
    wd = ImageDraw.Draw(wings)
    for ex in (28 * SCALE, w - 28 * SCALE):
        draw_diamond(wd, ex, mid_y, 3.0 * SCALE, fill=(*COL_ACCENT_ICE, 160))
    canvas.alpha_composite(wings)

    # Plaque body
    draw_glass_plaque(
        canvas,
        x1,
        y1,
        x2,
        y2,
        cut_1x=18,
        wing_1x=10,
        grad_stops=[
            (0.0, (*COL_CTA_TOP, 250)),
            (0.55, (28, 60, 112, 248)),
            (1.0, (*COL_CTA_BOT, 252)),
        ],
        rng=rng,
        border_alpha=250,
        inner_alpha=155,
        bokeh_count=20,
        glow_color=(88, 162, 255, 110),
    )

    # Hydrangea corner accents kept cleanly inside the 960x128 canvas
    htl = scale_with_alpha(ASSET_CORNER_TL, 82 * SCALE, 82 * SCALE, alpha_mul=0.96)
    htr = scale_with_alpha(ASSET_CORNER_TR, 82 * SCALE, 82 * SCALE, alpha_mul=0.96)
    canvas.alpha_composite(htl, (int(x1 - 10 * SCALE), int(y1 - 8 * SCALE)))
    canvas.alpha_composite(htr, (int(x2 - htr.width + 10 * SCALE), int(y1 - 8 * SCALE)))

    # Crisp CTA typography
    title_font = load_font(FONT_DISPLAY_BOLD, 30)
    sub_font = load_font(FONT_BODY_SEMIBOLD, 12.5)
    draw_glow_tracked_text(
        canvas,
        "DOWNLOAD FOR FREE",
        cx=mid_x,
        cy=mid_y - 11 * SCALE,
        font=title_font,
        fill=(*COL_TEXT_PRIMARY, 255),
        glow_rgba=(*COL_ACCENT_HYD, 150),
        tracking=3.2 * SCALE,
        glow_radius_1x=4.5,
        shadow_offset_1x=1.5,
    )
    draw_glow_tracked_text(
        canvas,
        "WINDOWS  •  LINUX  •  LAUNCHER  •  v0.8.23-STABLE",
        cx=mid_x,
        cy=mid_y + 20 * SCALE,
        font=sub_font,
        fill=(*COL_ACCENT_ICE, 245),
        glow_rgba=(*COL_ACCENT_HYD, 90),
        tracking=1.9 * SCALE,
        glow_radius_1x=2.5,
        shadow_offset_1x=1.0,
    )

    return finalize(canvas, tw, th, mode="RGBA")


def build_section_banner(
    title: str, subtitle: str, rng: random.Random
) -> Image.Image:
    """960x104 Twilight Glass section header plaque with wing lines and hydrangea corners."""
    tw, th = 960, 104
    w, h = tw * SCALE, th * SCALE
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pw, ph = 740 * SCALE, 74 * SCALE
    x1 = (w - pw) * 0.5
    y1 = (h - ph) * 0.5
    x2 = x1 + pw
    y2 = y1 + ph
    mid_x = w * 0.5
    mid_y = h * 0.5

    # Tapered horizontal wing lines extending outward
    wings = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_tapered_line(wings, 24 * SCALE, x1 - 12 * SCALE, mid_y, 2.2 * SCALE, COL_ACCENT_ICE, 0, 200)
    draw_tapered_line(wings, x2 + 12 * SCALE, w - 24 * SCALE, mid_y, 2.2 * SCALE, COL_ACCENT_ICE, 200, 0)
    wd = ImageDraw.Draw(wings)
    for ex in (24 * SCALE, w - 24 * SCALE):
        draw_diamond(wd, ex, mid_y, 2.8 * SCALE, fill=(*COL_ACCENT_ICE, 165))
    canvas.alpha_composite(wings)

    # Plaque fill and filigree frame
    draw_glass_plaque(
        canvas,
        x1,
        y1,
        x2,
        y2,
        cut_1x=14,
        wing_1x=8,
        grad_stops=[
            (0.0, (*COL_GLASS_TOP, 246)),
            (0.55, (*COL_GLASS_MID, 244)),
            (1.0, (*COL_GLASS_BOT, 248)),
        ],
        rng=rng,
        border_alpha=235,
        inner_alpha=125,
        bokeh_count=16,
        glow_color=(74, 134, 238, 72),
    )

    # Hydrangea corners tucked cleanly inside 960x104
    htl = scale_with_alpha(ASSET_CORNER_TL, 72 * SCALE, 72 * SCALE, alpha_mul=0.95)
    htr = scale_with_alpha(ASSET_CORNER_TR, 72 * SCALE, 72 * SCALE, alpha_mul=0.95)
    canvas.alpha_composite(htl, (int(x1 - 8 * SCALE), int(y1 - 8 * SCALE)))
    canvas.alpha_composite(htr, (int(x2 - htr.width + 8 * SCALE), int(y1 - 8 * SCALE)))

    # Centered title + subtitle
    title_font = load_font(FONT_DISPLAY_BOLD, 27)
    sub_font = load_font(FONT_BODY_SEMIBOLD, 11.5)
    draw_glow_tracked_text(
        canvas,
        title,
        cx=mid_x,
        cy=mid_y - 10 * SCALE,
        font=title_font,
        fill=(*COL_TEXT_PRIMARY, 255),
        glow_rgba=(*COL_ACCENT_HYD, 130),
        tracking=3.2 * SCALE,
        glow_radius_1x=3.8,
        shadow_offset_1x=1.4,
    )
    draw_glow_tracked_text(
        canvas,
        subtitle,
        cx=mid_x,
        cy=mid_y + 18 * SCALE,
        font=sub_font,
        fill=(*COL_ACCENT_ICE, 235),
        glow_rgba=(*COL_ACCENT_HYD, 80),
        tracking=2.0 * SCALE,
        glow_radius_1x=2.2,
        shadow_offset_1x=0.9,
    )

    return finalize(canvas, tw, th, mode="RGBA")


def draw_roadmap_row(
    canvas: Image.Image,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    code: str,
    title: str,
    badge: str,
    badge_fg: Tuple[int, int, int],
    badge_bg: Tuple[int, int, int],
    highlight: bool = False,
) -> None:
    """Draw one sleek chamfered roadmap row with zero text/pill overlap."""
    row_fill = (24, 53, 99, 240) if highlight else (15, 32, 62, 228)
    row_border = (*COL_BORDER_ICE, 232) if highlight else (*COL_BORDER_SOFT, 145)
    poly = chamfer_poly(x1, y1, x2, y2, cut=8 * SCALE)

    if highlight:
        glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).polygon(poly, fill=(116, 177, 253, 76))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=6 * SCALE))
        canvas.alpha_composite(glow)

    # Render row body on separate RGBA layer so alpha blends cleanly onto deep sapphire card
    row_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(row_layer)
    draw.polygon(poly, fill=row_fill)
    draw.line(poly + [poly[0]], fill=row_border, width=max(1, int((1.8 if highlight else 1.2) * SCALE)))

    # Left accent bar
    bar_h = (y2 - y1) - 18 * SCALE
    bar_y1 = y1 + 9 * SCALE
    bar_col = (*badge_fg, 240 if highlight else 205)
    draw.rectangle((x1 + 10 * SCALE, bar_y1, x1 + 13.5 * SCALE, bar_y1 + bar_h), fill=bar_col)

    mid_y = (y1 + y2) * 0.5

    # Right status pill (measured first so title can never overlap it)
    badge_font = load_font(FONT_BODY_BOLD, 11.2)
    bw, _, _ = measure_tracked_text(badge, badge_font, 0.9 * SCALE)
    pill_pad_x = 14 * SCALE
    pill_w = bw + pill_pad_x * 2
    pill_h = 28 * SCALE
    px2 = x2 - 16 * SCALE
    px1 = px2 - pill_w
    py1 = mid_y - pill_h * 0.5
    py2 = mid_y + pill_h * 0.5
    draw.rounded_rectangle(
        (px1, py1, px2, py2),
        radius=pill_h * 0.5,
        fill=(*badge_bg, 245),
        outline=(*badge_fg, 215),
        width=max(1, int(1.2 * SCALE)),
    )
    draw_tracked_text(
        draw,
        badge,
        cx=(px1 + px2) * 0.5,
        cy=mid_y,
        font=badge_font,
        fill=(*badge_fg, 255),
        tracking=0.9 * SCALE,
        anchor="center",
    )

    # Left chapter code label
    code_font = load_font(FONT_BODY_BOLD, 13.5)
    code_x = x1 + 26 * SCALE
    draw_tracked_text(
        draw,
        code.upper(),
        cx=code_x,
        cy=mid_y,
        font=code_font,
        fill=(*(COL_ACCENT_ICE if highlight else COL_TEXT_MUTED), 255),
        tracking=1.1 * SCALE,
        anchor="left",
    )

    # Chapter title (positioned in fixed column, auto-checked against pill left edge)
    title_x = x1 + 162 * SCALE
    max_title_w = (px1 - 18 * SCALE) - title_x
    t_size = 18.5
    title_font = load_font(FONT_DISPLAY_BOLD if highlight else FONT_DISPLAY_REG, t_size)
    while t_size > 13.5:
        tw_px, _, _ = measure_tracked_text(title, title_font, 0.2 * SCALE)
        if tw_px <= max_title_w:
            break
        t_size -= 0.5
        title_font = load_font(FONT_DISPLAY_BOLD if highlight else FONT_DISPLAY_REG, t_size)

    draw_tracked_text(
        draw,
        title,
        cx=title_x,
        cy=mid_y,
        font=title_font,
        fill=(*(COL_TEXT_PRIMARY if highlight else COL_TEXT_SECOND), 255),
        tracking=0.2 * SCALE,
        anchor="left",
    )
    canvas.alpha_composite(row_layer)


def draw_volume_header(
    canvas: Image.Image,
    x1: float,
    x2: float,
    cy: float,
    label: str,
    accent: Tuple[int, int, int],
) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    font = load_font(FONT_BODY_BOLD, 13.0)
    lw, _, _ = measure_tracked_text(label, font, 2.0 * SCALE)
    draw_diamond(draw, x1 + 8 * SCALE, cy, 4.2 * SCALE, fill=(*accent, 235))
    draw_tracked_text(
        draw,
        label,
        cx=x1 + 22 * SCALE,
        cy=cy,
        font=font,
        fill=(*accent, 250),
        tracking=2.0 * SCALE,
        anchor="left",
    )
    canvas.alpha_composite(layer)
    line_start = x1 + 22 * SCALE + lw + 16 * SCALE
    if line_start < x2:
        draw_tapered_line(canvas, line_start, x2, cy, 1.8 * SCALE, accent, 185, 0)


def build_roadmap_twilight(rng: random.Random) -> Image.Image:
    """960x1180 updated chapters roadmap matching Twilight Glass & Hydrangea."""
    tw, th = 960, 1180
    w, h = tw * SCALE, th * SCALE
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    x1, y1 = 30 * SCALE, 30 * SCALE
    x2, y2 = (tw - 30) * SCALE, (th - 30) * SCALE
    mid_x = w * 0.5

    draw_glass_plaque(
        canvas,
        x1,
        y1,
        x2,
        y2,
        cut_1x=22,
        wing_1x=0,
        grad_stops=[
            (0.0, (11, 23, 47, 252)),
            (0.5, (17, 36, 71, 252)),
            (1.0, (9, 19, 38, 254)),
        ],
        rng=rng,
        border_alpha=235,
        inner_alpha=120,
        bokeh_count=34,
        glow_color=(48, 102, 196, 85),
    )

    # Framing hydrangeas
    htl = scale_with_alpha(ASSET_CORNER_TL, 150 * SCALE, 150 * SCALE, alpha_mul=0.92)
    htr = scale_with_alpha(ASSET_CORNER_TR, 150 * SCALE, 150 * SCALE, alpha_mul=0.92)
    hbr = scale_with_alpha(ASSET_CORNER_BR, 128 * SCALE, 128 * SCALE, alpha_mul=0.88)
    canvas.alpha_composite(htl, (int(x1 - 12 * SCALE), int(y1 - 12 * SCALE)))
    canvas.alpha_composite(htr, (int(x2 - htr.width + 12 * SCALE), int(y1 - 12 * SCALE)))
    canvas.alpha_composite(hbr, (int(x2 - hbr.width + 8 * SCALE), int(y2 - hbr.height + 8 * SCALE)))

    # Title block
    draw_glow_tracked_text(
        canvas,
        "CHAPTERS ROADMAP",
        cx=mid_x,
        cy=108 * SCALE,
        font=load_font(FONT_DISPLAY_BOLD, 40),
        fill=(*COL_TEXT_PRIMARY, 255),
        glow_rgba=(*COL_ACCENT_HYD, 145),
        tracking=3.4 * SCALE,
        glow_radius_1x=5.0,
        shadow_offset_1x=1.8,
    )
    draw_glow_tracked_text(
        canvas,
        "THE BRIGHTEST NEON: SEMITONE RESONANCE",
        cx=mid_x,
        cy=150 * SCALE,
        font=load_font(FONT_BODY_SEMIBOLD, 13.5),
        fill=(*COL_ACCENT_ICE, 240),
        glow_rgba=(*COL_ACCENT_HYD, 85),
        tracking=2.4 * SCALE,
        glow_radius_1x=2.5,
        shadow_offset_1x=1.0,
    )

    # Center crest divider
    crest = scale_with_alpha(ASSET_CREST, 210 * SCALE, 52 * SCALE, alpha_mul=1.0)
    div_y = 198 * SCALE
    div_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_tapered_line(div_layer, 110 * SCALE, mid_x - crest.width * 0.34, div_y, 2.0 * SCALE, COL_ACCENT_ICE, 0, 180)
    draw_tapered_line(div_layer, mid_x + crest.width * 0.34, (tw - 110) * SCALE, div_y, 2.0 * SCALE, COL_ACCENT_ICE, 180, 0)
    canvas.alpha_composite(div_layer)
    canvas.alpha_composite(crest, (int(mid_x - crest.width * 0.5), int(div_y - crest.height * 0.5)))

    rx1 = 80 * SCALE
    rx2 = (tw - 80) * SCALE
    row_h = 56 * SCALE
    row_gap = 10 * SCALE

    # Volume I
    draw_volume_header(canvas, rx1, rx2, 258 * SCALE, "VOLUME I  •  COMPLETE", COL_OK_TEXT)
    vol1 = [
        ("Prologue", "First Meeting"),
        ("Chapter 1", "The Blue Sheep (Remake)"),
        ("Chapter 2", "In Search of A Friend"),
        ("Chapter 3", "Escapism"),
        ("Chapter 4.0", "Ark Aground"),
        ("Chapter 4.5", "From Exile to Constellation (Acts I & II)"),
    ]
    cy = 286 * SCALE
    for code, title in vol1:
        draw_roadmap_row(
            canvas, rx1, cy, rx2, cy + row_h,
            code, title, "PLAYABLE  •  EN / RU", COL_OK_TEXT, COL_OK_BG, highlight=False
        )
        cy += row_h + row_gap

    # Volume II
    vol2_header_y = cy + 32 * SCALE
    draw_volume_header(canvas, rx1, rx2, vol2_header_y, "VOLUME II  •  IN PROGRESS", COL_ACCENT_ICE)
    vol2 = [
        ("Chapter 5", "An Offer You Can't Refuse", "NEW  •  PLAYABLE  •  EN / RU", COL_NEW_TEXT, COL_NEW_BG, True),
        ("Chapter 6", "First row. Fifth seat.", "SCRIPT DONE  •  ART WIP", COL_WARN_TEXT, COL_WARN_BG, False),
        ("Chapter 7", "Fog of War", "SCRIPT DONE  •  ART WIP", COL_WARN_TEXT, COL_WARN_BG, False),
        ("Chapter 8", "School Days...?", "SCRIPT DONE  •  ART WIP", COL_WARN_TEXT, COL_WARN_BG, False),
        ("Chapter 9", "Resonating Dissonance", "SCRIPT DONE  •  ART WIP", COL_WARN_TEXT, COL_WARN_BG, False),
    ]
    cy = vol2_header_y + 28 * SCALE
    for code, title, badge, fg, bg, hl in vol2:
        draw_roadmap_row(
            canvas, rx1, cy, rx2, cy + row_h,
            code, title, badge, fg, bg, highlight=hl
        )
        cy += row_h + row_gap

    # Bottom decorative rule & footer stats
    foot_line_y = 1072 * SCALE
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_tapered_line(fl, 110 * SCALE, mid_x, foot_line_y, 1.5 * SCALE, COL_BORDER_SOFT, 0, 165)
    draw_tapered_line(fl, mid_x, (tw - 110) * SCALE, foot_line_y, 1.5 * SCALE, COL_BORDER_SOFT, 165, 0)
    canvas.alpha_composite(fl)

    draw = ImageDraw.Draw(canvas)
    draw_tracked_text(
        draw,
        "138,756 words across 160 scripts  •  Ren'Py 8  •  v0.8.23-stable",
        cx=mid_x,
        cy=1104 * SCALE,
        font=load_font(FONT_BODY_REG, 13.5),
        fill=(*COL_TEXT_MUTED, 235),
        tracking=1.1 * SCALE,
        anchor="center",
    )

    return finalize(canvas, tw, th, mode="RGBA")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Twilight Glass & Hydrangea itch.io page graphics."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Destination directory for generated PNGs (default: tools/output/itch_twilight).",
    )
    parser.add_argument(
        "--sync-promo",
        action="store_true",
        help="Also copy generated PNGs into source_assets/promo/itch_twilight/.",
    )
    args = parser.parse_args()

    out_dir: Path = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    rng = random.Random(42)

    assets = [
        ("header_twilight.png", build_header_twilight(rng)),
        ("bg_tile_twilight.png", build_bg_tile_twilight(rng)),
        ("banner_download.png", build_banner_download(rng)),
        ("divider_hydrangea.png", build_divider_hydrangea()),
        ("banner_story.png", build_section_banner("STORY", "THE SIGNAL FROM DEEP SPACE", rng)),
        ("banner_about.png", build_section_banner("ABOUT THE GAME", "SCI-FI MYSTERY  •  PSYCHOLOGICAL DRAMA", rng)),
        ("banner_features.png", build_section_banner("KEY FEATURES", "TWILIGHT GLASS UI  •  MINIGAMES  •  MODDING", rng)),
        ("banner_install.png", build_section_banner("INSTALLATION", "LAUNCHER  •  WINDOWS  •  LINUX  •  DLC", rng)),
        ("banner_community.png", build_section_banner("MODDING & COMMUNITY", "OPEN MOD API  •  CROWDIN  •  GITHUB", rng)),
        ("roadmap_twilight.png", build_roadmap_twilight(rng)),
    ]

    if args.sync_promo:
        PROMO_SYNC_DIR.mkdir(parents=True, exist_ok=True)

    for filename, img in assets:
        dst = out_dir / filename
        img.save(dst, format="PNG", optimize=True)
        kb = dst.stat().st_size / 1024.0
        print(f"SAVED {filename:24s} {img.size[0]}x{img.size[1]} {img.mode:4s} ({kb:6.1f} KB) -> {dst}")
        if args.sync_promo:
            sync_dst = PROMO_SYNC_DIR / filename
            shutil.copy2(dst, sync_dst)

    if args.sync_promo:
        print(f"SYNCED {len(assets)} PNGs -> {PROMO_SYNC_DIR}")


if __name__ == "__main__":
    main()
