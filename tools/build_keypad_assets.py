"""
Обработчик текстур физических 3×4 кодовых панелей (Nano Banana masters -> RGBA).

Читает исходники из `source_assets/images/minigames/keypad/`:
  - industrial_chassis_master.jpg
  - orbital_chassis_master.jpg
  - industrial_keycaps_master.jpg
  - orbital_keycaps_master.jpg

Выполняет чистую вырезку хромакея (#FF00FF) с удалением розового ореола (despill),
добавляет мягкую глубину/тень, выравнивает корпуса и генерирует 3D-состояния
кейкапов (`idle`, `hover`, `pressed` со смещением +4 px и сжатой тенью),
а также органически потёртые спрайты цифр `worn_digit_0..9.png` для «детективной»
потёртости клавиш (например, 1/9/8/4 в Главе 3) в `game/gui/minigames/keypad/`.
"""

import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, "source_assets", "images", "minigames", "keypad")
OUT_DIR = os.path.join(ROOT, "game", "gui", "minigames", "keypad")
FONT_BOLD = os.path.join(ROOT, "game", "fonts", "Manrope-Bold.ttf")


def remove_magenta_chromakey(img: Image.Image) -> Image.Image:
    """
    Чистое удаление фона #FF00FF с мягким антиалиасингом краёв и полным despill,
    чтобы на границах металла не оставалось розовой каймы.
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Мера «пурпурности»: высокий R и B при низком G
    min_rb = np.minimum(r, b)
    magenta_score = min_rb - g

    # Жёсткий фон: magenta_score > 110 -> alpha 0; переходная кромка: 38..110
    alpha = np.clip((108.0 - magenta_score) / 68.0, 0.0, 1.0)
    # Дополнительно проверяем близость к чистому #FF00FF
    dist_m = np.sqrt((255.0 - r) ** 2 + g ** 2 + (255.0 - b) ** 2)
    alpha = np.minimum(alpha, np.clip((dist_m - 65.0) / 75.0, 0.0, 1.0))

    # Despill: приглушаем паразитный пурпурный оттенок на граничных пикселях
    spill = np.clip(magenta_score - 18.0, 0.0, 255.0)
    edge_mask = (alpha > 0.0) & (alpha < 0.995)
    r_clean = np.where(edge_mask, r - spill * 0.85, np.where(magenta_score > 30.0, r - spill * 0.55, r))
    b_clean = np.where(edge_mask, b - spill * 0.85, np.where(magenta_score > 30.0, b - spill * 0.55, b))
    # Чуть нейтрализуем край в сторону тёмного металла
    r_clean = np.clip(r_clean, 0.0, 255.0)
    b_clean = np.clip(b_clean, 0.0, 255.0)

    out = np.stack([r_clean, g, b_clean, alpha * 255.0], axis=-1).astype(np.uint8)
    out_img = Image.fromarray(out, "RGBA")

    # Лёгкая чистка 1px ореола на альфе
    a_ch = out_img.split()[3]
    a_ch = a_ch.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.55))
    out_img.putalpha(a_ch)
    return out_img


def crop_tight_alpha(img: Image.Image, thresh: int = 16) -> Image.Image:
    a = np.array(img.split()[3])
    ys, xs = np.where(a >= thresh)
    if len(xs) == 0:
        return img
    return img.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def add_drop_shadow(img: Image.Image, pad: int = 24, offset=(0, 10), blur_r: float = 14.0, opacity: float = 0.62) -> Image.Image:
    w, h = img.size
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = img.split()[3]
    sh_a = a.point(lambda v: int(v * opacity))
    shadow = Image.new("RGBA", (w, h), (3, 6, 12, 255))
    shadow.putalpha(sh_a)
    sh_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh_layer.paste(shadow, (pad + offset[0], pad + offset[1]))
    sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(blur_r))
    canvas.alpha_composite(sh_layer)
    canvas.alpha_composite(img, (pad, pad))
    return canvas


def process_chassis(src_name: str, out_name: str, target_w: int, target_h: int):
    src_path = os.path.join(SRC_DIR, src_name)
    raw = Image.open(src_path)
    cut = crop_tight_alpha(remove_magenta_chromakey(raw))
    resized = cut.resize((target_w, target_h), Image.Resampling.LANCZOS)
    final = add_drop_shadow(resized, pad=22, offset=(0, 10), blur_r=13.0, opacity=0.66)
    out_path = os.path.join(OUT_DIR, out_name)
    final.save(out_path, "PNG", optimize=True)
    print(f"  [OK] {os.path.relpath(out_path, ROOT)} -> {final.size} (body {target_w}x{target_h}, pad=22)")
    return final, (22, 22, target_w, target_h)


def split_2x2_keycaps(src_name: str):
    """Разрезает 2x2 лист кейкапов на 4 чистых RGBA-спрайта: TL, TR, BL, BR."""
    raw = Image.open(os.path.join(SRC_DIR, src_name))
    w, h = raw.size
    mx, my = w // 2, h // 2
    quads = [
        raw.crop((0, 0, mx, my)),      # TL
        raw.crop((mx, 0, w, my)),      # TR
        raw.crop((0, my, mx, h)),      # BL
        raw.crop((mx, my, w, h)),      # BR
    ]
    cleaned = [crop_tight_alpha(remove_magenta_chromakey(q), thresh=24) for q in quads]
    return cleaned


def bake_keycap_states(cap_img: Image.Image, prefix: str, cap_w: int, cap_h: int, hover_img: Image.Image = None, hover_boost: float = 1.14):
    """
    Генерирует 3 физических 3D-состояния кейкапа одинакового размера (cap_w + 10, cap_h + 12):
      - idle:    приподнятый кейкап (y=1) + объёмная нижняя тень
      - hover:   приподнятый кейкап с подсветкой грани
      - pressed: утопленный кейкап (y=5, +4 px вниз!) + приглушённый верх + сжатая тень
    """
    cw, ch = cap_w + 10, cap_h + 12
    base = cap_img.resize((cap_w, cap_h), Image.Resampling.LANCZOS)

    def _compose(src, y_pos, sh_off, sh_blur, sh_op, darken=1.0):
        img = src
        if abs(darken - 1.0) > 0.001:
            img = ImageEnhance.Brightness(src).enhance(darken)
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        a = img.split()[3]
        sh = Image.new("RGBA", (cap_w, cap_h), (2, 4, 8, 255))
        sh.putalpha(a.point(lambda v: int(v * sh_op)))
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_layer.paste(sh, (5, y_pos + sh_off))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(sh_blur))
        canvas.alpha_composite(sh_layer)
        canvas.alpha_composite(img, (5, y_pos))
        return canvas

    idle = _compose(base, y_pos=1, sh_off=6, sh_blur=4.2, sh_op=0.72, darken=1.0)
    if hover_img is not None:
        h_src = hover_img.resize((cap_w, cap_h), Image.Resampling.LANCZOS)
        hover = _compose(h_src, y_pos=1, sh_off=6, sh_blur=4.2, sh_op=0.72, darken=1.0)
    else:
        hover = _compose(base, y_pos=1, sh_off=6, sh_blur=4.2, sh_op=0.70, darken=hover_boost)
    pressed = _compose(base, y_pos=5, sh_off=2, sh_blur=2.0, sh_op=0.82, darken=0.84)

    for state_name, im in (("idle", idle), ("hover", hover), ("pressed", pressed)):
        p = os.path.join(OUT_DIR, f"{prefix}_{state_name}.png")
        im.save(p, "PNG", optimize=True)
    print(f"  [OK] {prefix}_(idle|hover|pressed).png -> {cw}x{ch}")


def build_worn_digits():
    """
    Генерирует органически потёртые спрайты цифр 0..9 (64x64 RGBA) для эффекта
    частого использования клавиш (например, 1, 9, 8, 4 в Главе 3):
    краска в центре цифры слегка стёрта пальцами с микроцарапинами, но читаема.
    """
    w, h = 64, 64
    font = ImageFont.truetype(FONT_BOLD, 30)
    for d_idx in range(10):
        ch = str(d_idx)
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(img)
        bbox = dr.textbbox((0, 0), ch, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (w - tw) * 0.5 - bbox[0]
        ty = (h - th) * 0.5 - bbox[1]
        # Лёгкая тёмная подложка + чуть приглушённый слоново-белый пигмент
        dr.text((tx, ty + 1), ch, font=font, fill=(14, 16, 18, 170))
        dr.text((tx, ty), ch, font=font, fill=(214, 210, 198, 228))

        # Органическая маска истирания (палец чаще трёт центр и нижне-правую часть цифры)
        rng = random.Random(1984 + d_idx * 37)
        arr = np.array(img, dtype=np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx = w * (0.48 + rng.uniform(-0.05, 0.06))
        cy = h * (0.50 + rng.uniform(-0.05, 0.06))
        r2 = ((xx - cx) / 15.0) ** 2 + ((yy - cy) / 17.0) ** 2
        # В центре краска ослабевает до ~42-55%, по краям остаётся чёткой (~85-95%)
        rub_fade = 1.0 - 0.50 * np.exp(-r2 * 1.15)
        # Мелкие микро-потёртости (2-3 тонких диагональных штриха)
        scratch = np.ones((h, w), dtype=np.float32)
        for _ in range(3):
            sx0 = rng.uniform(18, 44)
            sy0 = rng.uniform(18, 44)
            ang = rng.uniform(-0.9, 0.9)
            dist_line = np.abs((xx - sx0) * math.sin(ang) - (yy - sy0) * math.cos(ang))
            dist_seg = np.abs((xx - sx0) * math.cos(ang) + (yy - sy0) * math.sin(ang))
            sm = np.exp(-(dist_line ** 2) / 1.4) * (dist_seg < rng.uniform(8.0, 14.0))
            scratch *= (1.0 - 0.42 * sm)

        arr[:, :, 3] = np.clip(arr[:, :, 3] * rub_fade * scratch, 0.0, 255.0)
        out_img = Image.fromarray(arr.astype(np.uint8), "RGBA")
        p = os.path.join(OUT_DIR, f"worn_digit_{ch}.png")
        out_img.save(p, "PNG", optimize=True)
    print("  [OK] worn_digit_0..9.png (64x64 RGBA detective wear prints)")


def build_led_sprites():
    """Рисует стеклянные светодиоды (выкл / красный / зелёный) для заводского корпуса."""
    w, h = 40, 40
    specs = {
        "led_off.png":   ((32, 38, 40, 210), (70, 78, 82, 120), None),
        "led_red.png":   ((255, 58, 50, 255), (255, 210, 200, 230), (255, 42, 36, 175)),
        "led_green.png": ((84, 245, 138, 255), (225, 255, 235, 230), (62, 230, 120, 175)),
    }
    for name, (core, spec, glow_c) in specs.items():
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if glow_c is not None:
            g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            gd.ellipse((7, 7, 33, 33), fill=glow_c)
            g = g.filter(ImageFilter.GaussianBlur(5.5))
            img.alpha_composite(g)
        d = ImageDraw.Draw(img)
        d.ellipse((11, 11, 29, 29), fill=core)
        d.ellipse((14, 13, 21, 19), fill=spec)
        img.save(os.path.join(OUT_DIR, name), "PNG", optimize=True)
    print("  [OK] led_(off|red|green).png (40x40 RGBA)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # 1. Корпуса (соотношение 3:4 -> 476x640 тело + 22px тень = 520x684)
    process_chassis("industrial_chassis_master.jpg", "industrial_chassis.png", 476, 640)
    process_chassis("orbital_chassis_master.jpg", "orbital_chassis.png", 476, 640)

    # 2. Заводские 3D-кейкапы (TL=clean, TR=worn, BL=clr, BR=ok) -> 94x68 тело (104x80 с тенью)
    ind_clean, ind_worn, ind_clr, ind_ok = split_2x2_keycaps("industrial_keycaps_master.jpg")
    bake_keycap_states(ind_clean, "ind_key_std",  94, 68, hover_boost=1.16)
    bake_keycap_states(ind_worn,  "ind_key_worn", 94, 68, hover_boost=1.16)
    bake_keycap_states(ind_clr,   "ind_key_clr",  94, 68, hover_boost=1.18)
    bake_keycap_states(ind_ok,    "ind_key_ok",   94, 68, hover_boost=1.18)

    # 3. Орбитальные 3D-кейкапы (TL=std, TR=hover_cyan, BL=clr, BR=ok) -> 94x68 тело (104x80 с тенью)
    orb_std, orb_hov, orb_clr, orb_ok = split_2x2_keycaps("orbital_keycaps_master.jpg")
    bake_keycap_states(orb_std, "orb_key_std", 94, 68, hover_img=orb_hov)
    bake_keycap_states(orb_clr, "orb_key_clr", 94, 68, hover_boost=1.20)
    bake_keycap_states(orb_ok,  "orb_key_ok",  94, 68, hover_boost=1.20)

    # 4. Органически потёртые цифры 0..9 + светодиоды
    build_worn_digits()
    build_led_sprites()
    print("All keypad RGBA assets built successfully!")


if __name__ == "__main__":
    main()
