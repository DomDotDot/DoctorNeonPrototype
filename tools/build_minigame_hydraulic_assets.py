"""
Генератор графических PNG-ассетов для ремастера калибровки гидравлики
Стенда №4 (314 PSI / π, Робототехника Главы 5) и модульного экрана Game Over.

Рисует чистые RGBA-ассеты (4x суперсэмплинг) в `game/gui/minigames/hydraulic/`:
  - ampoule_cyto_v.png     (240x96)  — светящаяся алая стеклянная ампула «Цито-В»
  - ampoule_crack_1.png    (240x96)  — стадия трещин 1 (<80% целостности)
  - ampoule_crack_2.png    (240x96)  — стадия трещин 2 (<55% целостности)
  - ampoule_crack_3.png    (240x96)  — критическая сетка трещин (<30%)
  - ampoule_shattered.png  (240x96)  — осколки лопнувшей ампулы (0%)
  - clamp_jaw_left.png     (128x168) — левая стальная клешня гидроманипулятора
  - clamp_jaw_right.png    (128x168) — правая стальная клешня гидроманипулятора
  - ic_valve_pump.png      (48x48)   — иконка клапана нагнетания (+ PSI)
  - ic_valve_vent.png      (48x48)   — иконка клапана стравливания (- PSI)
  - ic_valve_damper.png    (48x48)   — иконка гидродемпфера (гашение инерции)
  - ic_shatter_alert.png   (64x64)   — иконка разбитой ампулы / тревоги Game Over
"""

import math
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "game", "gui", "minigames", "hydraulic")
SS = 4
WHITE = (255, 255, 255, 255)


def _new(w, h):
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _save(img, name, w, h):
    os.makedirs(OUT_DIR, exist_ok=True)
    out = img.resize((w, h), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    out.save(path, "PNG", optimize=True)
    return path


def _poly_line(d, pts, width, fill=WHITE):
    if len(pts) < 2:
        return
    r = width * 0.5
    d.line(pts, fill=fill, width=width, joint="curve")
    for x, y in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def build_ampoule_cyto_v():
    w, h = 240, 96
    img, d = _new(w, h)

    # Мягкое алое внешнее свечение ампулы
    glow = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((36 * SS, 18 * SS, 198 * SS, 78 * SS), radius=24 * SS, fill=(255, 58, 52, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14 * SS))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)

    # Стеклянный корпус колбы (основной цилиндр + сужающийся носик справа)
    body = (34 * SS, 20 * SS, 168 * SS, 76 * SS)
    neck = (160 * SS, 35 * SS, 214 * SS, 61 * SS)
    d.rounded_rectangle(neck, radius=12 * SS, fill=(72, 22, 28, 220), outline=(210, 232, 250, 210), width=int(2.2 * SS))
    d.rounded_rectangle(body, radius=18 * SS, fill=(68, 16, 22, 235), outline=(215, 235, 255, 230), width=int(2.6 * SS))

    # Алый раствор «Цито-В» внутри (градиент-полосы яркого биореагента)
    d.rounded_rectangle((42 * SS, 27 * SS, 162 * SS, 69 * SS), radius=12 * SS, fill=(212, 38, 44, 245))
    d.rounded_rectangle((46 * SS, 31 * SS, 158 * SS, 52 * SS), radius=8 * SS, fill=(255, 86, 76, 230))
    d.rounded_rectangle((162 * SS, 40 * SS, 204 * SS, 56 * SS), radius=7 * SS, fill=(232, 54, 52, 230))
    # Пузырьки реагента внутри
    for bx, by, br in ((64, 56, 3.2), (96, 44, 2.4), (124, 58, 3.8), (144, 48, 2.2), (180, 48, 2.4)):
        d.ellipse(((bx - br) * SS, (by - br) * SS, (bx + br) * SS, (by + br) * SS), fill=(255, 215, 205, 190))

    # Металлические торцевые кольца-заглушки
    d.rounded_rectangle((22 * SS, 24 * SS, 40 * SS, 72 * SS), radius=5 * SS, fill=(108, 128, 152, 255), outline=(200, 222, 244, 240), width=int(1.8 * SS))
    d.rectangle((26 * SS, 28 * SS, 31 * SS, 68 * SS), fill=(168, 194, 220, 180))
    d.rounded_rectangle((158 * SS, 26 * SS, 170 * SS, 70 * SS), radius=3 * SS, fill=(98, 118, 144, 255), outline=(195, 218, 242, 230), width=int(1.6 * SS))

    # Чёткий стеклянный верхний и нижний блик
    d.rounded_rectangle((46 * SS, 24 * SS, 152 * SS, 31 * SS), radius=3 * SS, fill=(255, 245, 245, 175))
    d.rounded_rectangle((54 * SS, 66 * SS, 142 * SS, 71 * SS), radius=2 * SS, fill=(255, 195, 195, 110))
    d.rounded_rectangle((172 * SS, 38 * SS, 202 * SS, 43 * SS), radius=2 * SS, fill=(255, 242, 242, 165))

    return _save(img, "ampoule_cyto_v.png", w, h)


def _draw_cracks(paths, name):
    w, h = 240, 96
    img, d = _new(w, h)
    # Мягкое яркое свечение вдоль трещин
    glow = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for pts, lw in paths:
        spts = [(x * SS, y * SS) for x, y in pts]
        _poly_line(gd, spts, int((lw + 2.2) * SS), fill=(255, 180, 170, 180))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=2.5 * SS))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    for pts, lw in paths:
        spts = [(x * SS, y * SS) for x, y in pts]
        _poly_line(d, spts, int(lw * SS), fill=(255, 248, 248, 245))
    return _save(img, name, w, h)


def build_ampoule_cracks():
    c1 = [
        ([(102, 22), (98, 36), (108, 49), (103, 62)], 2.0),
        ([(98, 36), (86, 42)], 1.3),
    ]
    c2 = c1 + [
        ([(108, 49), (125, 42), (138, 28)], 1.8),
        ([(125, 42), (136, 56), (146, 70)], 1.6),
        ([(72, 72), (80, 56), (94, 52)], 1.6),
    ]
    c3 = c2 + [
        ([(54, 24), (66, 40), (80, 56)], 1.8),
        ([(66, 40), (50, 56), (45, 70)], 1.4),
        ([(138, 28), (154, 38), (152, 58)], 1.5),
        ([(103, 62), (118, 73)], 1.5),
        ([(178, 37), (186, 48), (180, 59)], 1.4),
    ]
    p1 = _draw_cracks(c1, "ampoule_crack_1.png")
    p2 = _draw_cracks(c2, "ampoule_crack_2.png")
    p3 = _draw_cracks(c3, "ampoule_crack_3.png")

    # Разбитая вдребезги ампула (осколки и всплеск алого реагента)
    w, h = 240, 96
    img, d = _new(w, h)
    glow = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((58 * SS, 10 * SS, 178 * SS, 86 * SS), fill=(255, 48, 42, 165))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=12 * SS))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)

    # Брызги реагента
    for sx, sy, sr in ((72, 24, 5), (156, 20, 6), (110, 78, 7), (86, 68, 4), (148, 72, 5), (122, 16, 4)):
        d.ellipse(((sx - sr) * SS, (sy - sr) * SS, (sx + sr) * SS, (sy + sr) * SS), fill=(235, 52, 48, 220))

    # Острые осколки стекла
    shards = [
        [(62, 34), (92, 22), (82, 46)],
        [(98, 26), (130, 18), (116, 44)],
        [(136, 30), (168, 24), (154, 52)],
        [(70, 64), (104, 52), (92, 78)],
        [(112, 54), (144, 62), (124, 82)],
        [(40, 44), (58, 36), (52, 58)],
        [(172, 42), (198, 38), (186, 60)],
    ]
    for poly in shards:
        sp = [(x * SS, y * SS) for x, y in poly]
        d.polygon(sp, fill=(255, 195, 195, 195), outline=(255, 250, 250, 245))

    p4 = _save(img, "ampoule_shattered.png", w, h)
    return [p1, p2, p3, p4]


def build_clamp_jaws():
    """Рисует левую стальную клешню манипулятора и зеркалит в правую."""
    w, h = 128, 168
    img, d = _new(w, h)
    steel_dark = (46, 62, 86, 255)
    steel_mid  = (74, 96, 128, 255)
    steel_hi   = (136, 168, 208, 255)
    rubber     = (28, 36, 52, 255)

    # Горизонтальный гидроцилиндр слева
    d.rounded_rectangle((0, 62 * SS, 42 * SS, 106 * SS), radius=4 * SS, fill=steel_dark, outline=steel_hi, width=int(2.2 * SS))
    d.rectangle((4 * SS, 68 * SS, 38 * SS, 76 * SS), fill=steel_hi)

    # Верхний и нижний стальные рычаги-захваты
    top_arm = [(34 * SS, 64 * SS), (66 * SS, 22 * SS), (116 * SS, 22 * SS), (116 * SS, 42 * SS), (76 * SS, 42 * SS), (52 * SS, 74 * SS)]
    bot_arm = [(34 * SS, 104 * SS), (66 * SS, 146 * SS), (116 * SS, 146 * SS), (116 * SS, 126 * SS), (76 * SS, 126 * SS), (52 * SS, 94 * SS)]
    d.polygon(top_arm, fill=steel_mid, outline=steel_hi)
    d.polygon(bot_arm, fill=steel_mid, outline=steel_hi)
    _poly_line(d, top_arm + [top_arm[0]], int(2.2 * SS), fill=steel_hi)
    _poly_line(d, bot_arm + [bot_arm[0]], int(2.2 * SS), fill=steel_hi)

    # Центральный шарнирный блок с болтом
    d.rounded_rectangle((28 * SS, 56 * SS, 64 * SS, 112 * SS), radius=10 * SS, fill=steel_dark, outline=steel_hi, width=int(2.4 * SS))
    d.ellipse((38 * SS, 76 * SS, 54 * SS, 92 * SS), fill=steel_mid, outline=(200, 224, 248, 255), width=int(2.0 * SS))

    # Резиновые накладки губок (соприкасаются с ампулой)
    d.rounded_rectangle((106 * SS, 20 * SS, 124 * SS, 52 * SS), radius=5 * SS, fill=rubber, outline=(120, 152, 192, 230), width=int(1.8 * SS))
    d.rounded_rectangle((106 * SS, 116 * SS, 124 * SS, 148 * SS), radius=5 * SS, fill=rubber, outline=(120, 152, 192, 230), width=int(1.8 * SS))
    # Вертикальный упор
    d.rounded_rectangle((96 * SS, 52 * SS, 110 * SS, 116 * SS), radius=4 * SS, fill=steel_dark, outline=steel_hi, width=int(1.8 * SS))

    left_path = _save(img, "clamp_jaw_left.png", w, h)
    right_img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    right_path = _save(right_img, "clamp_jaw_right.png", w, h)
    return [left_path, right_path]


def build_valve_icons():
    paths = []

    # 1. ic_valve_pump.png (48x48) — мини-манометр со стрелкой вверх
    w, h = 48, 48
    img, d = _new(w, h)
    lw = int(2.6 * SS)
    d.ellipse((6 * SS, 6 * SS, 42 * SS, 42 * SS), outline=WHITE, width=lw)
    _poly_line(d, [(24 * SS, 30 * SS), (32 * SS, 14 * SS)], lw)
    d.ellipse((20.5 * SS, 26.5 * SS, 27.5 * SS, 33.5 * SS), fill=WHITE)
    # Верхняя стрелка +
    _poly_line(d, [(14 * SS, 18 * SS), (18 * SS, 14 * SS), (22 * SS, 18 * SS)], int(2.2 * SS))
    paths.append(_save(img, "ic_valve_pump.png", w, h))

    # 2. ic_valve_vent.png (48x48) — вентиль-маховик со спицами
    img, d = _new(w, h)
    d.ellipse((6 * SS, 6 * SS, 42 * SS, 42 * SS), outline=WHITE, width=lw)
    d.ellipse((19 * SS, 19 * SS, 29 * SS, 29 * SS), outline=WHITE, width=lw)
    for deg in (0, 60, 120, 180, 240, 300):
        a = math.radians(deg)
        x0, y0 = 24 + 5.5 * math.cos(a), 24 + 5.5 * math.sin(a)
        x1, y1 = 24 + 17.5 * math.cos(a), 24 + 17.5 * math.sin(a)
        _poly_line(d, [(x0 * SS, y0 * SS), (x1 * SS, y1 * SS)], int(2.2 * SS))
    paths.append(_save(img, "ic_valve_vent.png", w, h))

    # 3. ic_valve_damper.png (48x48) — поршень-демпфер со скобами гашения
    img, d = _new(w, h)
    d.rounded_rectangle((11 * SS, 10 * SS, 37 * SS, 26 * SS), radius=4 * SS, outline=WHITE, width=lw)
    _poly_line(d, [(17 * SS, 18 * SS), (31 * SS, 18 * SS)], lw)
    _poly_line(d, [(24 * SS, 26 * SS), (24 * SS, 39 * SS)], lw)
    _poly_line(d, [(12 * SS, 39 * SS), (36 * SS, 39 * SS)], lw)
    _poly_line(d, [(16 * SS, 33 * SS), (32 * SS, 33 * SS)], int(2.0 * SS))
    paths.append(_save(img, "ic_valve_damper.png", w, h))

    # 4. ic_shatter_alert.png (64x64) — расколотая ампула в круге тревоги для Game Over
    w2, h2 = 64, 64
    img, d = _new(w2, h2)
    lw2 = int(3.0 * SS)
    d.ellipse((5 * SS, 5 * SS, 59 * SS, 59 * SS), outline=WHITE, width=lw2)
    # Контур треснутой капсулы по диагонали
    _poly_line(d, [(17 * SS, 24 * SS), (30 * SS, 24 * SS), (27 * SS, 32 * SS), (32 * SS, 40 * SS), (17 * SS, 40 * SS), (17 * SS, 24 * SS)], int(2.4 * SS))
    _poly_line(d, [(36 * SS, 24 * SS), (48 * SS, 24 * SS), (48 * SS, 40 * SS), (38 * SS, 40 * SS), (33 * SS, 32 * SS), (36 * SS, 24 * SS)], int(2.4 * SS))
    # Осколки вверх и вниз
    _poly_line(d, [(32 * SS, 13 * SS), (32 * SS, 19 * SS)], int(2.4 * SS))
    _poly_line(d, [(32 * SS, 45 * SS), (32 * SS, 51 * SS)], int(2.4 * SS))
    paths.append(_save(img, "ic_shatter_alert.png", w2, h2))

    return paths


def main():
    files = []
    files.append(build_ampoule_cyto_v())
    files.extend(build_ampoule_cracks())
    files.extend(build_clamp_jaws())
    files.extend(build_valve_icons())
    for p in files:
        print(f"  [OK] {os.path.relpath(p, ROOT)} ({os.path.getsize(p)} B)")
    print(f"Generated {len(files)} hydraulic assets in {os.path.relpath(OUT_DIR, ROOT)}")


if __name__ == "__main__":
    main()
