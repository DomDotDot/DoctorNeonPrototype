"""
Генератор векторных PNG-глифов логических вентилей и иконок для
Модуля Логики Коридора B (Глава 5 — терминал «Нексус»).

Рисует чистые белые символы (RGBA, 4x суперсэмплинг) в `game/gui/minigames/logic/`:
  - gate_and.png   (96x54) — IEEE символ AND (два входа, D-корпус, выход)
  - gate_or.png    (96x54) — IEEE символ OR  (вогнутый вход, стреловидный корпус)
  - gate_xor.png   (96x54) — IEEE символ XOR (двойная входная дуга + OR)
  - gate_not.png   (96x54) — IEEE символ NOT (треугольник + инверсионный кружок)
  - gate_nand.png  (96x54) — IEEE символ NAND (AND + инверсионный кружок)
  - ic_hazard.png  (48x48) — треугольник предупреждения КЗ с молнией
  - ic_lock.png    (32x32) — замок аппаратно зафиксированной шины
"""

import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "game", "gui", "minigames", "logic")

SS = 4  # 4x суперсэмплинг для идеального антиалиасинга
WHITE = (255, 255, 255, 255)


def _new_canvas(w, h):
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _save(img, name, w, h):
    os.makedirs(OUT_DIR, exist_ok=True)
    out = img.resize((w, h), Image.Resampling.LANCZOS)
    path = os.path.join(OUT_DIR, name)
    out.save(path, "PNG", optimize=True)
    return path


def _draw_polyline(draw, pts, width, fill=WHITE):
    if len(pts) < 2:
        return
    r = width * 0.5
    draw.line(pts, fill=fill, width=width, joint="curve")
    for x, y in pts:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def _cubic_bezier(p0, p1, p2, p3, steps=36):
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def _arc_points(cx, cy, rx, ry, deg_start, deg_end, steps=36):
    pts = []
    for i in range(steps + 1):
        a = math.radians(deg_start + (deg_end - deg_start) * (i / float(steps)))
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def build_gate_and(has_bubble=False):
    w, h = 96, 54
    img, d = _new_canvas(w, h)
    lw = int(3.2 * SS)
    cy = 27 * SS

    # Входные лапки (две слева)
    x_in_l = 4 * SS
    x_body_l = 24 * SS if not has_bubble else 20 * SS
    y_in1 = 16 * SS
    y_in2 = 38 * SS
    _draw_polyline(d, [(x_in_l, y_in1), (x_body_l, y_in1)], lw)
    _draw_polyline(d, [(x_in_l, y_in2), (x_body_l, y_in2)], lw)

    # D-образный корпус AND
    top_y = 8 * SS
    bot_y = 46 * SS
    rad = (bot_y - top_y) * 0.5
    arc_cx = (52 if not has_bubble else 46) * SS

    outline = [(x_body_l, bot_y), (x_body_l, top_y), (arc_cx, top_y)]
    outline += _arc_points(arc_cx, cy, rad, rad, -90, 90, 40)
    outline.append((x_body_l, bot_y))
    _draw_polyline(d, outline, lw)

    x_right = arc_cx + rad
    if has_bubble:
        br = 5.2 * SS
        bcx = x_right + br + 1.0 * SS
        d.ellipse((bcx - br, cy - br, bcx + br, cy + br), outline=WHITE, width=lw)
        _draw_polyline(d, [(bcx + br, cy), (92 * SS, cy)], lw)
    else:
        _draw_polyline(d, [(x_right, cy), (92 * SS, cy)], lw)

    return _save(img, "gate_nand.png" if has_bubble else "gate_and.png", w, h)


def build_gate_or(is_xor=False):
    w, h = 96, 54
    img, d = _new_canvas(w, h)
    lw = int(3.2 * SS)
    cy = 27 * SS

    top_y = 8 * SS
    bot_y = 46 * SS
    x_back = (27 if is_xor else 22) * SS
    x_tip = 73 * SS

    # Вогнутая задняя дуга
    back_curve = _cubic_bezier(
        (x_back, top_y),
        (x_back + 11 * SS, 18 * SS),
        (x_back + 11 * SS, 36 * SS),
        (x_back, bot_y),
        steps=32,
    )
    # Верхняя и нижняя стреловидные дуги к носу
    top_curve = _cubic_bezier(
        (x_back, top_y),
        (x_back + 22 * SS, top_y),
        (x_tip - 8 * SS, top_y + 5 * SS),
        (x_tip, cy),
        steps=36,
    )
    bot_curve = _cubic_bezier(
        (x_tip, cy),
        (x_tip - 8 * SS, bot_y - 5 * SS),
        (x_back + 22 * SS, bot_y),
        (x_back, bot_y),
        steps=36,
    )

    _draw_polyline(d, back_curve, lw)
    _draw_polyline(d, top_curve, lw)
    _draw_polyline(d, bot_curve, lw)

    if is_xor:
        dx = -7.5 * SS
        xor_arc = [(x + dx, y) for (x, y) in back_curve]
        _draw_polyline(d, xor_arc, lw)
        x_in_end = x_back + dx + 3.8 * SS
    else:
        x_in_end = x_back + 5.2 * SS

    # Две входные лапки
    _draw_polyline(d, [(4 * SS, 16 * SS), (x_in_end, 16 * SS)], lw)
    _draw_polyline(d, [(4 * SS, 38 * SS), (x_in_end, 38 * SS)], lw)
    # Выходная лапка
    _draw_polyline(d, [(x_tip, cy), (92 * SS, cy)], lw)

    return _save(img, "gate_xor.png" if is_xor else "gate_or.png", w, h)


def build_gate_not():
    w, h = 96, 54
    img, d = _new_canvas(w, h)
    lw = int(3.2 * SS)
    cy = 27 * SS

    x_left = 26 * SS
    x_tip = 63 * SS
    top_y = 9 * SS
    bot_y = 45 * SS

    # Входная лапка (одна по центру!)
    _draw_polyline(d, [(4 * SS, cy), (x_left, cy)], lw)

    # Треугольник инвертора
    tri = [(x_left, top_y), (x_tip, cy), (x_left, bot_y), (x_left, top_y)]
    _draw_polyline(d, tri, lw)

    # Инверсионный кружок
    br = 5.4 * SS
    bcx = x_tip + br + 1.2 * SS
    d.ellipse((bcx - br, cy - br, bcx + br, cy + br), outline=WHITE, width=lw)

    # Выходная лапка
    _draw_polyline(d, [(bcx + br, cy), (92 * SS, cy)], lw)

    return _save(img, "gate_not.png", w, h)


def build_ic_hazard():
    w, h = 48, 48
    img, d = _new_canvas(w, h)
    lw = int(2.8 * SS)

    # Треугольник опасности
    tri = [
        (24 * SS, 5 * SS),
        (43 * SS, 40 * SS),
        (5 * SS, 40 * SS),
        (24 * SS, 5 * SS),
    ]
    _draw_polyline(d, tri, lw)

    # Молния КЗ внутри
    bolt = [
        (26 * SS, 15 * SS),
        (20 * SS, 26 * SS),
        (26 * SS, 26 * SS),
        (22 * SS, 36 * SS),
    ]
    _draw_polyline(d, bolt, int(2.6 * SS))
    return _save(img, "ic_hazard.png", w, h)


def build_ic_lock():
    w, h = 32, 32
    img, d = _new_canvas(w, h)
    lw = int(2.4 * SS)

    # Дужка замка
    arch = _arc_points(16 * SS, 12 * SS, 6 * SS, 6.5 * SS, 180, 360, 28)
    _draw_polyline(d, [(10 * SS, 15 * SS)] + arch + [(22 * SS, 15 * SS)], lw)

    # Корпус замка
    d.rounded_rectangle(
        (7 * SS, 14 * SS, 25 * SS, 27 * SS),
        radius=3 * SS,
        outline=WHITE,
        width=lw,
    )
    # Скважина
    d.ellipse((14.2 * SS, 18.2 * SS, 17.8 * SS, 21.8 * SS), fill=WHITE)
    _draw_polyline(d, [(16 * SS, 20 * SS), (16 * SS, 23.5 * SS)], int(2.0 * SS))
    return _save(img, "ic_lock.png", w, h)


def main():
    files = [
        build_gate_and(has_bubble=False),
        build_gate_or(is_xor=False),
        build_gate_or(is_xor=True),
        build_gate_not(),
        build_gate_and(has_bubble=True),
        build_ic_hazard(),
        build_ic_lock(),
    ]
    for p in files:
        print(f"  [OK] {os.path.relpath(p, ROOT)} ({os.path.getsize(p)} B)")
    print(f"Generated {len(files)} logic assets in {os.path.relpath(OUT_DIR, ROOT)}")


if __name__ == "__main__":
    main()
