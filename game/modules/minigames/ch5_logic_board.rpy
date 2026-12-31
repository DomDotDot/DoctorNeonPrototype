################################################################################
## Глава 5 · Коридор B — Модуль Логики («Живая логическая плата Нексуса»)
## Semitone Resonance — 3 нарастающих процедурных каскада, 5 сменных DIP-чипов
## (AND / OR / XOR / NOT / NAND), 60 FPS GLSL 300 GPU-дорожки с бегущим током,
## защита от короткого замыкания (КЗ) и двойная проверка истинности (Фаза A / B).
################################################################################

init -5 python:
    import math as _lg_math
    import random as _lg_rng
    import time as _lg_time

    # ==========================================================================
    # GLSL 300 GPU-шейдер подложки печатной платы (сетка переходных отверстий)
    # ==========================================================================
    renpy.register_shader("custom.nexus_pcb_bg",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform float u_time;
            uniform float u_alert;
            uniform float u_flash_mode;
            uniform float u_flash_alpha;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 px = v_tex_coord * u_size;
            vec2 d = (v_tex_coord - vec2(0.5, 0.5)) * 2.0;
            float r2 = dot(d, d);
            float vig = smoothstep(0.35, 1.45, sqrt(r2 + 0.0001));

            // Глубокий индиго-стеклотекстолит печатной платы
            vec3 col = mix(vec3(0.044, 0.072, 0.130), vec3(0.022, 0.036, 0.072), vig);

            // Тонкая матрица переходных отверстий (dot-grid каждые 26 px)
            vec2 cell = mod(px + vec2(13.0, 13.0), 26.0) - vec2(13.0, 13.0);
            float dot_d = sqrt(dot(cell, cell) + 0.0001);
            float dot_m = clamp((1.65 - dot_d) / 0.85 + 0.5, 0.0, 1.0);
            col = mix(col, vec3(0.18, 0.30, 0.48), dot_m * 0.42);

            // Сверхтонкие направляющие шёлкографии каждые 104 px
            vec2 maj = abs(mod(px + vec2(52.0, 52.0), 104.0) - vec2(52.0, 52.0));
            float gx = clamp((0.65 - maj.x) / 0.55 + 0.5, 0.0, 1.0);
            float gy = clamp((0.65 - maj.y) / 0.55 + 0.5, 0.0, 1.0);
            col = mix(col, vec3(0.14, 0.24, 0.40), max(gx, gy) * 0.20);

            // Мягкое красное свечение по краям при активной тревоге КЗ / таймера
            if (u_alert > 0.01) {
                float edge = smoothstep(0.45, 1.35, sqrt(r2 + 0.0001));
                float pulse = 0.65 + 0.35 * sin(u_time * 5.2);
                col += vec3(0.34, 0.04, 0.05) * edge * u_alert * pulse;
            }

            // Вспышка при фиксации каскада (1.0=OK) или КЗ (2.0=ERR)
            if (u_flash_alpha > 0.005) {
                vec3 fcol = (u_flash_mode > 1.5) ? vec3(0.95, 0.16, 0.14) : vec3(0.30, 0.92, 0.66);
                col = clamp(col + fcol * (u_flash_alpha * 0.24), 0.0, 1.0);
            }

            fragment_color = vec4(clamp(col, 0.0, 1.0), 1.0);
        """
    )

    # ==========================================================================
    # GLSL 300 GPU-шейдер 3-сегментной 45°-скошенной дорожки с бегущим током
    # (один draw-call на всю линию: p0 -> p1 -> p2 -> p3, без швов на углах)
    # ==========================================================================
    renpy.register_shader("custom.nexus_pcb_wire3",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform vec2 u_p0;
            uniform vec2 u_p1;
            uniform vec2 u_p2;
            uniform vec2 u_p3;
            uniform float u_state;
            uniform float u_time;
            uniform float u_no_flash;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            vec2 pcb_seg(vec2 p, vec2 a, vec2 b) {
                vec2 ba = b - a;
                float len2 = dot(ba, ba);
                if (len2 < 0.001) {
                    return vec2(length(p - a), 0.0);
                }
                float h = clamp(dot(p - a, ba) / len2, 0.0, 1.0);
                float d = length(p - a - ba * h);
                return vec2(d, h * sqrt(len2));
            }
        """,
        fragment_300="""
            vec2 px = v_tex_coord * u_size;

            float l0 = length(u_p1 - u_p0);
            float l1 = length(u_p2 - u_p1);

            vec2 s0 = pcb_seg(px, u_p0, u_p1);
            vec2 s1 = pcb_seg(px, u_p1, u_p2);
            vec2 s2 = pcb_seg(px, u_p2, u_p3);

            float d = s0.x;
            float arc_s = s0.y;
            if (s1.x < d) {
                d = s1.x;
                arc_s = l0 + s1.y;
            }
            if (s2.x < d) {
                d = s2.x;
                arc_s = l0 + l1 + s2.y;
            }

            // Контактные пятачки (solder pads) на концах дорожки
            float pad0 = length(px - u_p0);
            float pad1 = length(px - u_p3);
            float pad_d = min(pad0, pad1);

            float core_m = clamp((2.35 - d) / 1.15 + 0.5, 0.0, 1.0);
            float hot_m  = clamp((1.05 - d) / 0.85 + 0.5, 0.0, 1.0);
            float pad_m  = clamp((4.20 - pad_d) / 1.10 + 0.5, 0.0, 1.0);

            vec3 col = vec3(0.0);
            float alpha = 0.0;

            if (u_state < 0.5) {
                // Обесточенная дорожка (0) — строго premultiplied alpha (rgb = col * alpha)!
                float off_m = max(core_m, pad_m);
                alpha = clamp(off_m * 0.80, 0.0, 1.0);
                col = mix(vec3(0.18, 0.27, 0.42), vec3(0.28, 0.42, 0.62), hot_m * 0.55) * alpha;
            } else if (u_state < 1.5) {
                // Живой сигнал (1) — циановый светящийся поток с бегущими импульсами
                float wave = (u_no_flash > 0.5) ? 0.55 : (0.50 + 0.50 * sin(arc_s * 0.055 - u_time * 7.2));
                float pulse = wave * wave * wave;
                float glow = exp(-(d * d) * 0.042) * (0.48 + 0.24 * pulse);
                if (glow < 0.004) { glow = 0.0; }
                float body = max(core_m, pad_m);
                vec3 base_c = mix(vec3(0.32, 0.78, 1.0), vec3(0.86, 0.98, 1.0), clamp(hot_m * 0.65 + pulse * 0.45, 0.0, 1.0));
                alpha = clamp(max(body, glow), 0.0, 1.0);
                col = base_c * alpha;
            } else if (u_state < 2.5) {
                // Короткое замыкание / КЗ (2) — алый аварийный разряд
                float wave = (u_no_flash > 0.5) ? 0.65 : (0.50 + 0.50 * sin(arc_s * 0.075 - u_time * 11.5));
                float pulse = wave * wave;
                float glow = exp(-(d * d) * 0.036) * (0.62 + 0.30 * pulse);
                if (glow < 0.004) { glow = 0.0; }
                float body = max(core_m, pad_m);
                vec3 base_c = mix(vec3(1.0, 0.26, 0.20), vec3(1.0, 0.86, 0.72), clamp(hot_m * 0.55 + pulse * 0.40, 0.0, 1.0));
                alpha = clamp(max(body, glow), 0.0, 1.0);
                col = base_c * alpha;
            } else {
                // Зафиксированный каскад (3) — золотисто-изумрудный поток
                float wave = (u_no_flash > 0.5) ? 0.55 : (0.50 + 0.50 * sin(arc_s * 0.050 - u_time * 6.0));
                float glow = exp(-(d * d) * 0.042) * (0.52 + 0.20 * wave);
                if (glow < 0.004) { glow = 0.0; }
                float body = max(core_m, pad_m);
                vec3 base_c = mix(vec3(0.42, 0.94, 0.66), vec3(1.0, 0.94, 0.66), clamp(hot_m * 0.50 + wave * 0.35, 0.0, 1.0));
                alpha = clamp(max(body, glow), 0.0, 1.0);
                col = base_c * alpha;
            }

            fragment_color = vec4(clamp(col, 0.0, 1.0), clamp(alpha, 0.0, 1.0));
        """
    )


init -2 python:
    # ==========================================================================
    # Справочник 5 логических DIP-микрочипов (цвета, глифы, формулы, шпаргалки)
    # ==========================================================================
    LOGIC_GATES_2PIN = ("AND", "OR", "XOR", "NAND")
    LOGIC_ALL_GATES  = ("AND", "OR", "XOR", "NOT", "NAND")

    LOGIC_GATE_META = {
        "AND": {
            "pins": 2,
            "color": "#5cc8ff",
            "bg": "#0f243eee",
            "bg_sel": "#173c68f5",
            "icon": "gui/minigames/logic/gate_and.png",
            "key": "Q",
            "formula": "1 & 1 → 1",
            "short_ru": _("Оба входа = 1"),
            "truth": "0+0→0  ·  0+1→0  ·  1+0→0  ·  1+1→1",
            "truth_rows": ((0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 1)),
            "desc_ru": _("Выдаёт 1 только когда ОБА входа равны 1."),
        },
        "OR": {
            "pins": 2,
            "color": "#6ce8a4",
            "bg": "#0f2a22ee",
            "bg_sel": "#164436f5",
            "icon": "gui/minigames/logic/gate_or.png",
            "key": "W",
            "formula": "1 | 0 → 1",
            "short_ru": _("Хотя бы один = 1"),
            "truth": "0+0→0  ·  0+1→1  ·  1+0→1  ·  1+1→1",
            "truth_rows": ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)),
            "desc_ru": _("Выдаёт 1, если ХОТЯ БЫ ОДИН вход равен 1."),
        },
        "XOR": {
            "pins": 2,
            "color": "#ffdf78",
            "bg": "#2b2410ee",
            "bg_sel": "#473a17f5",
            "icon": "gui/minigames/logic/gate_xor.png",
            "key": "E",
            "formula": "A ≠ B → 1",
            "short_ru": _("Входы РАЗНЫЕ"),
            "truth": "0+0→0  ·  0+1→1  ·  1+0→1  ·  1+1→0",
            "truth_rows": ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)),
            "desc_ru": _("Выдаёт 1 только когда входы РАЗНЫЕ (0 и 1)."),
        },
        "NOT": {
            "pins": 1,
            "color": "#c48bff",
            "bg": "#24163cee",
            "bg_sel": "#3c2364f5",
            "icon": "gui/minigames/logic/gate_not.png",
            "key": "R",
            "formula": "0 → 1 / 1 → 0",
            "short_ru": _("Инвертор (1-PIN)"),
            "truth": "0 → 1   ·   1 → 0",
            "truth_rows": ((0, 1), (1, 0)),
            "desc_ru": _("Меняет сигнал на противоположный (ставится в фиолетовый слот)."),
        },
        "NAND": {
            "pins": 2,
            "color": "#ff9c64",
            "bg": "#2f1b10ee",
            "bg_sel": "#4c2a17f5",
            "icon": "gui/minigames/logic/gate_nand.png",
            "key": "T",
            "formula": "!(1 & 1)",
            "short_ru": _("Всё, кроме 1 и 1"),
            "truth": "0+0→1  ·  0+1→1  ·  1+0→1  ·  1+1→0",
            "truth_rows": ((0, 0, 1), (0, 1, 1), (1, 0, 1), (1, 1, 0)),
            "desc_ru": _("Выдаёт 1 всегда, КРОМЕ случая когда оба входа 1."),
        },
    }

    # Размеры элементов на печатной плате 1480x520
    PCB_W = 1480
    PCB_H = 520
    BUS_W, BUS_H   = 226, 62
    SOCK_W, SOCK_H = 206, 108
    INV_W, INV_H   = 166, 78
    GATE_W, GATE_H = 258, 92
    KZ_BOX_W, KZ_BOX_H = 102, 64

    _ch5_logic_engine = None

    def _eval_gate_2pin(kind, a, b):
        if kind is None or a is None or b is None:
            return None
        if kind == "AND":
            return 1 if (a and b) else 0
        if kind == "OR":
            return 1 if (a or b) else 0
        if kind == "XOR":
            return 1 if (a != b) else 0
        if kind == "NAND":
            return 0 if (a and b) else 1
        return None

    def _eval_inv_1pin(chip, val):
        if val is None:
            return None
        if chip == "NOT":
            return 0 if val else 1
        return val

    def _make_bevel_wire(x0, y0, x1, y1, mid_x, state):
        """Строит 4-точечную 45°-скошенную полилинию (p0 -> p1 -> p2 -> p3)."""
        dy = float(y1 - y0)
        if abs(dy) < 2.0:
            mx = (x0 + x1) * 0.5
            return (float(x0), float(y0), mx, float(y0), mx, float(y1), float(x1), float(y1), float(state))
        bevel = min(abs(dy) * 0.5, 24.0)
        lo = float(x0) + 8.0
        hi = float(x1) - 8.0
        mx = max(lo + 2.0, min(hi - 2.0, float(mid_x)))
        b = min(bevel, mx - lo, hi - mx)
        b = max(0.0, b)
        return (
            float(x0), float(y0),
            mx - b, float(y0),
            mx + b, float(y1),
            float(x1), float(y1),
            float(state),
        )

    # ==========================================================================
    # Процедурный генератор и верификатор 3 каскадов (< 2 мс на всю серию)
    # ==========================================================================
    def _gen_cascade_1():
        """
        Каскад I: 3 шины (1 фиксирована, 2 управляемы), S1(A,B)->INV1->GATE I,
        S2(B,C)->GATE II. Лоток: 3 чипа 2-PIN + 1 чип NOT.
        """
        for _ in range(250):
            locked_idx = _lg_rng.choice([0, 1, 2])
            locked_val = _lg_rng.choice([0, 1])
            tray2 = _lg_rng.sample(LOGIC_GATES_2PIN, 3)
            sols = []
            non_or_sols = []
            for b0 in ([locked_val] if locked_idx == 0 else [0, 1]):
                for b1 in ([locked_val] if locked_idx == 1 else [0, 1]):
                    for b2 in ([locked_val] if locked_idx == 2 else [0, 1]):
                        for g1 in tray2:
                            for g2 in tray2:
                                if g1 == g2:
                                    continue
                                s1 = _eval_gate_2pin(g1, b0, b1)
                                s2 = _eval_gate_2pin(g2, b1, b2)
                                for inv1 in (None, "NOT"):
                                    v1 = _eval_inv_1pin(inv1, s1)
                                    if v1 == 1 and s2 == 1:
                                        entry = ([b0, b1, b2], {"S1": g1, "S2": g2}, {"INV1": inv1})
                                        sols.append(entry)
                                        if g1 != "OR" and g2 != "OR":
                                            non_or_sols.append(entry)
            if non_or_sols and 1 <= len(sols) <= 16:
                sol = _lg_rng.choice(non_or_sols)
                init_buses = [locked_val if i == locked_idx else 0 for i in range(3)]
                tray = sorted(tray2, key=lambda g: LOGIC_ALL_GATES.index(g)) + ["NOT"]
                return {
                    "id": 1,
                    "buses_init": init_buses,
                    "locked_buses": {locked_idx: locked_val},
                    "tray": tray,
                    "solution": sol,
                }
        # Гарантированный детерминированный fallback
        return {
            "id": 1,
            "buses_init": [1, 0, 0],
            "locked_buses": {0: 1},
            "tray": ["AND", "XOR", "NAND", "NOT"],
            "solution": ([1, 0, 1], {"S1": "XOR", "S2": "XOR"}, {"INV1": None}),
        }

    def _gen_cascade_2():
        """
        Каскад II: 4 шины (2 фиксированы, 2 управляемы), S1(A,B)->INV1, S2(C,D)->INV2,
        S3(INV1, INV2)->GATE II, INV1->GATE I, КЗ=AND(tap0, tap1)->GUARD КЗ (0).
        Лоток: AND, OR, XOR, NOT, NAND.
        """
        for _ in range(250):
            locked_idxs = set(_lg_rng.sample([0, 1, 2, 3], 2))
            lvals = {i: _lg_rng.choice([0, 1]) for i in locked_idxs}
            fault_mode = _lg_rng.choice([0, 1, 2])
            sols = []
            strict_sols = []
            for b0 in ([lvals[0]] if 0 in locked_idxs else [0, 1]):
                for b1 in ([lvals[1]] if 1 in locked_idxs else [0, 1]):
                    for b2 in ([lvals[2]] if 2 in locked_idxs else [0, 1]):
                        for b3 in ([lvals[3]] if 3 in locked_idxs else [0, 1]):
                            for g1 in LOGIC_GATES_2PIN:
                                s1 = _eval_gate_2pin(g1, b0, b1)
                                for g2 in LOGIC_GATES_2PIN:
                                    if g2 == g1:
                                        continue
                                    s2 = _eval_gate_2pin(g2, b2, b3)
                                    for g3 in LOGIC_GATES_2PIN:
                                        if g3 in (g1, g2):
                                            continue
                                        for inv_pos in (None, "INV1", "INV2"):
                                            iv1 = "NOT" if inv_pos == "INV1" else None
                                            iv2 = "NOT" if inv_pos == "INV2" else None
                                            v1 = _eval_inv_1pin(iv1, s1)
                                            v2 = _eval_inv_1pin(iv2, s2)
                                            s3 = _eval_gate_2pin(g3, v1, v2)
                                            if fault_mode == 0:
                                                kz = 1 if (v1 and v2) else 0
                                            elif fault_mode == 1:
                                                kz = 1 if (s1 and v2) else 0
                                            else:
                                                kz = 1 if (v1 and s2) else 0
                                            if v1 == 1 and s3 == 1 and kz == 0:
                                                entry = (
                                                    [b0, b1, b2, b3],
                                                    {"S1": g1, "S2": g2, "S3": g3},
                                                    {"INV1": iv1, "INV2": iv2},
                                                )
                                                sols.append(entry)
                                                if inv_pos is not None and "OR" not in (g1, g2, g3):
                                                    strict_sols.append(entry)
            if strict_sols and 2 <= len(sols) <= 44:
                sol = _lg_rng.choice(strict_sols)
                init_buses = [lvals[i] if i in locked_idxs else 0 for i in range(4)]
                return {
                    "id": 2,
                    "buses_init": init_buses,
                    "locked_buses": lvals,
                    "fault_mode": fault_mode,
                    "tray": list(LOGIC_ALL_GATES),
                    "solution": sol,
                }
        return {
            "id": 2,
            "buses_init": [1, 0, 1, 0],
            "locked_buses": {0: 1, 2: 1},
            "fault_mode": 0,
            "tray": list(LOGIC_ALL_GATES),
            "solution": ([1, 0, 1, 1], {"S1": "XOR", "S2": "AND", "S3": "NAND"}, {"INV1": None, "INV2": "NOT"}),
        }

    def _gen_cascade_3():
        """
        Каскад III: Двойная фаза истинности (ФАЗА A + ФАЗА B).
        4 системные шины, S1(A,B)->INV1->GATE I, S2(B,C)->INV2->GATE II,
        S3(C,D)->GATE III, КЗ=AND(S1_raw, S2_raw)->GUARD КЗ (0).
        Солвер гарантирует: 1..2 точных решения, без NOT решить невозможно!
        """
        for _ in range(400):
            pa = [_lg_rng.choice([0, 1]) for _ in range(4)]
            pb = [_lg_rng.choice([0, 1]) for _ in range(4)]
            if pa == pb or sum(1 for x, y in zip(pa, pb) if x != y) < 2:
                continue
            sols = []
            no_not = 0
            for g1 in LOGIC_GATES_2PIN:
                s1a = _eval_gate_2pin(g1, pa[0], pa[1])
                s1b = _eval_gate_2pin(g1, pb[0], pb[1])
                for g2 in LOGIC_GATES_2PIN:
                    if g2 == g1:
                        continue
                    s2a = _eval_gate_2pin(g2, pa[1], pa[2])
                    s2b = _eval_gate_2pin(g2, pb[1], pb[2])
                    kza = 1 if (s1a and s2a) else 0
                    kzb = 1 if (s1b and s2b) else 0
                    if kza or kzb:
                        continue
                    for g3 in LOGIC_GATES_2PIN:
                        if g3 in (g1, g2):
                            continue
                        s3a = _eval_gate_2pin(g3, pa[2], pa[3])
                        s3b = _eval_gate_2pin(g3, pb[2], pb[3])
                        if s3a != 1 or s3b != 1:
                            continue
                        for inv_pos in (None, "INV1", "INV2"):
                            iv1 = "NOT" if inv_pos == "INV1" else None
                            iv2 = "NOT" if inv_pos == "INV2" else None
                            g1a = _eval_inv_1pin(iv1, s1a)
                            g1b = _eval_inv_1pin(iv1, s1b)
                            g2a = _eval_inv_1pin(iv2, s2a)
                            g2b = _eval_inv_1pin(iv2, s2b)
                            if g1a == 1 and g1b == 1 and g2a == 1 and g2b == 1:
                                if inv_pos is None:
                                    no_not += 1
                                sols.append((None, {"S1": g1, "S2": g2, "S3": g3}, {"INV1": iv1, "INV2": iv2}))
            if no_not == 0 and 1 <= len(sols) <= 2:
                return {
                    "id": 3,
                    "phase_a": pa,
                    "phase_b": pb,
                    "tray": list(LOGIC_ALL_GATES),
                    "solution": sols[0],
                    "sol_count": len(sols),
                }
        return {
            "id": 3,
            "phase_a": [0, 0, 1, 1],
            "phase_b": [1, 1, 0, 1],
            "tray": list(LOGIC_ALL_GATES),
            "solution": (None, {"S1": "XOR", "S2": "NAND", "S3": "OR"}, {"INV1": "NOT", "INV2": None}),
            "sol_count": 1,
        }

    # ==========================================================================
    # Основной движок логической платы Коридора B
    # ==========================================================================
    class NexusLogicBoardEngine(renpy.store.object):

        def __init__(self):
            self.reset()

        def reset(self):
            self.cascades = {
                1: _gen_cascade_1(),
                2: _gen_cascade_2(),
                3: _gen_cascade_3(),
            }
            self.cascade = 1
            self.phase = "A"
            self.selected_chip = None
            self.hover_chip = None
            self.hover_target = None

            self.errors_count = 0
            self.shake_nonce = 0
            self.flash_mode = 0.0   # 1=OK, 2=ERR
            self.flash_alpha = 0.0
            self.lock_anim_timer = 0.0
            self.pending_next_cascade = False
            self.completed = False
            self.complete_delay = 0.0
            self.alarm_banner_timer = 0.0

            self.banner_title = __("КАСКАД I · ИНИЦИАЛИЗАЦИЯ ЛОГИЧЕСКОЙ ШИНЫ")
            self.banner_sub = __("Выберите чип внизу и вставьте в сокет. Первый клик запустит 150-секундный отсчёт!")
            self.banner_tone = "info"

            self._last_perf_t = _lg_time.perf_counter()
            self._load_cascade(1)

        def _load_cascade(self, idx):
            self.cascade = int(idx)
            self.phase = "A"
            self.selected_chip = None
            self.hover_chip = None
            self.hover_target = None
            cfg = self.cascades[self.cascade]

            if self.cascade == 1:
                self.buses = list(cfg["buses_init"])
                self.slots = {"S1": None, "S2": None}
                self.invs = {"INV1": None}
                if not self.alarm_banner_timer > 0.0:
                    self.banner_title = __("КАСКАД I · ИНИЦИАЛИЗАЦИЯ ЛОГИЧЕСКОЙ ШИНЫ")
                    self.banner_sub = __("Запитайте ЗАТВОР I и ЗАТВОР II (1), затем нажмите «ЗАМКНУТЬ КАСКАД».")
                    self.banner_tone = "info"
            elif self.cascade == 2:
                self.buses = list(cfg["buses_init"])
                self.slots = {"S1": None, "S2": None, "S3": None}
                self.invs = {"INV1": None, "INV2": None}
                self.banner_title = __("КАСКАД II · КОНТУР ЗАЩИТЫ ОТ КЗ")
                self.banner_sub = __("Откройте ЗАТВОР I и II (1), но удержите ЗАЩИТУ КЗ в 0 — иначе короткое замыкание!")
                self.banner_tone = "warn"
            else:
                self.buses = list(cfg["phase_a"])
                self.slots = {"S1": None, "S2": None, "S3": None}
                self.invs = {"INV1": None, "INV2": None}
                self.banner_title = __("КАСКАД III · ДВОЙНАЯ ФАЗА ИСТИННОСТИ (A + B)")
                self.banner_sub = __("Переключайте «ФАЗА A / ФАЗА B» (Tab): все 3 затвора должны быть 1 и КЗ = 0 в ОБЕИХ фазах!")
                self.banner_tone = "warn"

            self._sync_store()

        def _sync_store(self):
            ev = self.evaluate()
            store.ch5_logic_cascade = self.cascade
            store.ch5_logic_phase = self.phase
            store.ch5_logic_kz = bool(ev.get("kz_active", False))
            store.ch5_logic_ready = bool(ev.get("all_ok", False))
            store.ch5_logic_errors = self.errors_count

        def _arm_nexus_timer(self):
            """
            Запускает глобальный 150-секундный таймер перегрузки на первом действии
            прямо внутри экрана платы — без выкидывания в диалог и без потери секунд.
            """
            if getattr(store, "ch5_satellite_timer_active", False):
                return
            store.ch5_satellite_timer_active = True
            store.ch5_satellite_timer_start = renpy.time.time()
            store.ch5_satellite_timer_duration = NEXUS_TIMER_DURATION
            renpy.show_screen("global_satellite_timer_screen")
            self.alarm_banner_timer = 4.6
            self.banner_title = __("АВАРИЙНЫЙ КОНТУР АКТИВИРОВАН — 150 СЕКУНД ДО ПЕРЕГРУЗКИ!")
            self.banner_sub = __("Замкните все 3 каскада стойки B и бегите запускать генератор в Коридоре C!")
            self.banner_tone = "err"
            nexus_play_sfx("logic_alarm_start", volume=0.92, channel="ui_sfx1")

        def _set_flash(self, mode, strength=1.0):
            no_flash = bool(getattr(persistent, "reduce_flashes", False))
            self.flash_mode = float(mode)
            self.flash_alpha = min(0.40, strength) if no_flash else float(strength)

        def get_tray_chips(self):
            return list(self.cascades[self.cascade]["tray"])

        def find_chip_location(self, chip_name):
            for k, v in self.slots.items():
                if v == chip_name:
                    return k
            for k, v in self.invs.items():
                if v == chip_name:
                    return k
            return None

        def is_bus_locked(self, idx):
            if self.cascade == 3:
                return True
            return idx in self.cascades[self.cascade].get("locked_buses", {})

        def get_active_buses(self, force_phase=None):
            if self.cascade == 3:
                ph = self.phase if force_phase is None else force_phase
                cfg = self.cascades[3]
                return list(cfg["phase_a"] if ph == "A" else cfg["phase_b"])
            return list(self.buses)

        def toggle_bus(self, idx):
            if self.completed or self.pending_next_cascade:
                return
            if self.is_bus_locked(idx) or idx < 0 or idx >= len(self.buses):
                return
            self._arm_nexus_timer()
            self.buses[idx] = 0 if self.buses[idx] else 1
            nexus_play_sfx("logic_bus_toggle", volume=0.88, channel="sound")
            self._sync_store()

        def set_phase(self, ph):
            if self.cascade != 3 or self.completed or self.pending_next_cascade:
                return
            if ph in ("A", "B") and ph != self.phase:
                self.phase = ph
                nexus_play_sfx("logic_phase_switch", volume=0.86, channel="ui_sfx")
                self._sync_store()

        def toggle_phase(self):
            if self.cascade == 3:
                self.set_phase("B" if self.phase == "A" else "A")

        def select_tray_chip(self, chip_name):
            if self.completed or self.pending_next_cascade:
                return
            if chip_name not in self.get_tray_chips():
                return
            loc = self.find_chip_location(chip_name)
            if loc is not None:
                # Быстрое извлечение чипа по клику в лотке + немедленный выбор
                self._arm_nexus_timer()
                if loc in self.slots:
                    self.slots[loc] = None
                elif loc in self.invs:
                    self.invs[loc] = None
                self.selected_chip = chip_name
                nexus_play_sfx("logic_chip_eject", volume=0.82, channel="sound")
                self._sync_store()
                return

            if self.selected_chip == chip_name:
                self.selected_chip = None
            else:
                self.selected_chip = chip_name
                nexus_play_sfx("logic_phase_switch", volume=0.55, channel="ui_sfx")
            self._sync_store()

        def click_socket(self, sock_id, is_inv=False, force_eject=False):
            if self.completed or self.pending_next_cascade:
                return
            target_map = self.invs if is_inv else self.slots
            if sock_id not in target_map:
                return
            cur = target_map[sock_id]

            # ПКМ или принудительный сброс -> сразу вернуть чип в лоток
            if force_eject:
                if cur is not None:
                    self._arm_nexus_timer()
                    target_map[sock_id] = None
                    nexus_play_sfx("logic_chip_eject", volume=0.85, channel="sound")
                    self._sync_store()
                return

            # Если выбран совместимый чип -> вставить (или поменять местами)
            req_pins = 1 if is_inv else 2
            if self.selected_chip is not None:
                sel_pins = LOGIC_GATE_META[self.selected_chip]["pins"]
                if sel_pins == req_pins:
                    self._arm_nexus_timer()
                    # Убираем выбранный чип со старого места, если он где-то стоял
                    old_loc = self.find_chip_location(self.selected_chip)
                    if old_loc in self.slots:
                        self.slots[old_loc] = None
                    elif old_loc in self.invs:
                        self.invs[old_loc] = None
                    target_map[sock_id] = self.selected_chip
                    self.selected_chip = None
                    nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                    self._sync_store()
                    return
                else:
                    # Несовместимый сокет (например 2-PIN чип в 1-PIN слот)
                    if is_inv:
                        self.banner_title = __("НЕСОВМЕСТИМЫЙ СЛОТ · ТОЛЬКО ЧИП NOT (1-PIN)")
                        self.banner_sub = __("Фиолетовый слот принимает только 1-контактный инвертор NOT.")
                    else:
                        self.banner_title = __("НЕСОВМЕСТИМЫЙ СЛОТ · НУЖЕН 2-PIN ЧИП")
                        self.banner_sub = __("В широкий сокет ставятся AND, OR, XOR или NAND.")
                    self.banner_tone = "warn"
                    nexus_play_sfx("logic_chip_eject", volume=0.65, channel="ui_sfx")
                    return

            # Если в сокете уже стоит чип и ничего не выбрано -> извлечь в лоток
            if cur is not None:
                self._arm_nexus_timer()
                target_map[sock_id] = None
                nexus_play_sfx("logic_chip_eject", volume=0.85, channel="sound")
                self._sync_store()
                return

            # Умный 1-клик для пустого фиолетового 1-PIN слота: сразу ставим NOT, если он свободен!
            if is_inv and "NOT" in self.get_tray_chips():
                self._arm_nexus_timer()
                old_not = self.find_chip_location("NOT")
                if old_not in self.invs:
                    self.invs[old_not] = None
                self.invs[sock_id] = "NOT"
                nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                self._sync_store()
                return

            # Если пустой 2-PIN сокет и в лотке остался ровно 1 свободный 2-PIN чип -> авто-вставка!
            if not is_inv:
                free_2 = [c for c in self.get_tray_chips() if LOGIC_GATE_META[c]["pins"] == 2 and self.find_chip_location(c) is None]
                if len(free_2) == 1:
                    self._arm_nexus_timer()
                    self.slots[sock_id] = free_2[0]
                    nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                    self._sync_store()
                    return
                self.banner_title = __("ВЫБЕРИТЕ ЧИП В ЛОТКЕ ВНИЗУ (КЛАВИШИ Q / W / E / T)")
                self.banner_sub = __("Кликните по нужному микрочипу внизу, а затем по этому сокету.")
                self.banner_tone = "info"

        def _eval_single(self, buses):
            """Вычисляет все узлы, выходы и КЗ для одного вектора шин."""
            if self.cascade == 1:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[1], buses[2])
                v1 = _eval_inv_1pin(self.invs["INV1"], s1)
                g1 = v1
                g2 = s2
                ok = (g1 == 1 and g2 == 1)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2, "INV1": v1},
                    "gates": {"G1": g1, "G2": g2},
                    "kz": 0,
                    "ok": ok,
                }
            elif self.cascade == 2:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[2], buses[3])
                v1 = _eval_inv_1pin(self.invs["INV1"], s1)
                v2 = _eval_inv_1pin(self.invs["INV2"], s2)
                s3 = _eval_gate_2pin(self.slots["S3"], v1, v2)
                fm = self.cascades[2]["fault_mode"]
                if fm == 0:
                    kz_a, kz_b = v1, v2
                elif fm == 1:
                    kz_a, kz_b = s1, v2
                else:
                    kz_a, kz_b = v1, s2
                kz = 1 if (kz_a == 1 and kz_b == 1) else 0
                ok = (v1 == 1 and s3 == 1 and kz == 0)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2, "INV1": v1, "INV2": v2, "S3": s3, "KZ_A": kz_a, "KZ_B": kz_b},
                    "gates": {"G1": v1, "G2": s3},
                    "kz": kz,
                    "ok": ok,
                }
            else:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[1], buses[2])
                s3 = _eval_gate_2pin(self.slots["S3"], buses[2], buses[3])
                v1 = _eval_inv_1pin(self.invs["INV1"], s1)
                v2 = _eval_inv_1pin(self.invs["INV2"], s2)
                kz = 1 if (s1 == 1 and s2 == 1) else 0
                ok = (v1 == 1 and v2 == 1 and s3 == 1 and kz == 0)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2, "S3": s3, "INV1": v1, "INV2": v2},
                    "gates": {"G1": v1, "G2": v2, "G3": s3},
                    "kz": kz,
                    "ok": ok,
                }

        def evaluate(self):
            """Возвращает полное состояние активного каскада (включая обе фазы для Каскада III)."""
            if self.cascade == 3:
                ev_a = self._eval_single(self.get_active_buses("A"))
                ev_b = self._eval_single(self.get_active_buses("B"))
                cur = ev_a if self.phase == "A" else ev_b
                all_ok = bool(ev_a["ok"] and ev_b["ok"])
                kz_any = bool(ev_a["kz"] or ev_b["kz"])
                return {
                    "view": cur,
                    "phase_a": ev_a,
                    "phase_b": ev_b,
                    "all_ok": all_ok,
                    "kz_active": bool(cur["kz"]),
                    "kz_any": kz_any,
                }
            else:
                cur = self._eval_single(self.get_active_buses())
                return {
                    "view": cur,
                    "phase_a": cur,
                    "phase_b": None,
                    "all_ok": bool(cur["ok"]),
                    "kz_active": bool(cur["kz"]),
                    "kz_any": bool(cur["kz"]),
                }

        def build_wires(self):
            """Возвращает список 45°-дорожек (x0,y0,x1,y1,x2,y2,x3,y3,state) для текущего каскада."""
            ev = self.evaluate()
            v = ev["view"]
            buses = v["buses"]
            n = v["nodes"]
            kz = v["kz"]
            locked_st = 3.0 if (self.pending_next_cascade or self.completed) else None

            def _st(val, is_kz_line=False):
                if locked_st is not None:
                    return locked_st
                if is_kz_line and kz:
                    return 2.0
                return 1.0 if val == 1 else 0.0

            wires = []
            if self.cascade == 1:
                # Шины A(120), B(260), C(400) -> S1(446,102), S2(446,310) -> INV1(816,117) -> G1(1188,156), G2(1188,364)
                wires.append(_make_bevel_wire(260, 120, 446, 134, 344, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 260, 446, 178, 356, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 260, 446, 342, 356, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 400, 446, 386, 344, _st(buses[2])))
                wires.append(_make_bevel_wire(652, 156, 816, 156, 734, _st(n["S1"])))
                wires.append(_make_bevel_wire(982, 156, 1188, 156, 1085, _st(n["INV1"])))
                wires.append(_make_bevel_wire(652, 364, 1188, 364, 920, _st(n["S2"])))

            elif self.cascade == 2:
                # Шины A(119), B(225), C(331), D(437) -> S1(364,88), S2(364,314)
                wires.append(_make_bevel_wire(260, 119, 364, 120, 312, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 225, 364, 164, 312, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 331, 364, 346, 312, _st(buses[2])))
                wires.append(_make_bevel_wire(260, 437, 364, 390, 312, _st(buses[3])))
                # S1 -> INV1, S2 -> INV2
                wires.append(_make_bevel_wire(570, 142, 654, 142, 612, _st(n["S1"])))
                wires.append(_make_bevel_wire(570, 368, 654, 368, 612, _st(n["S2"])))
                # INV1 -> GATE I(1188, 96) и S3.in0(908, 212)
                wires.append(_make_bevel_wire(820, 142, 1188, 96, 878, _st(n["INV1"])))
                wires.append(_make_bevel_wire(820, 142, 908, 212, 864, _st(n["INV1"])))
                # INV2 -> S3.in1(908, 256)
                wires.append(_make_bevel_wire(820, 368, 908, 256, 864, _st(n["INV2"])))
                # S3 -> GATE II(1188, 234)
                wires.append(_make_bevel_wire(1114, 234, 1188, 234, 1151, _st(n["S3"])))
                # Отводы на аппаратный узел КЗ (962, 430) и (962, 458) -> GUARD КЗ (1188, 444)
                fm = self.cascades[2]["fault_mode"]
                if fm == 0:
                    wires.append(_make_bevel_wire(820, 142, 962, 430, 846, _st(n["INV1"], is_kz_line=(n["INV1"] == 1))))
                    wires.append(_make_bevel_wire(820, 368, 962, 458, 886, _st(n["INV2"], is_kz_line=(n["INV2"] == 1))))
                elif fm == 1:
                    wires.append(_make_bevel_wire(570, 142, 962, 430, 612, _st(n["S1"], is_kz_line=(n["S1"] == 1))))
                    wires.append(_make_bevel_wire(820, 368, 962, 458, 886, _st(n["INV2"], is_kz_line=(n["INV2"] == 1))))
                else:
                    wires.append(_make_bevel_wire(820, 142, 962, 430, 846, _st(n["INV1"], is_kz_line=(n["INV1"] == 1))))
                    wires.append(_make_bevel_wire(570, 368, 962, 458, 612, _st(n["S2"], is_kz_line=(n["S2"] == 1))))
                wires.append(_make_bevel_wire(1064, 444, 1188, 444, 1126, 2.0 if kz else (locked_st if locked_st is not None else 0.0)))

            else:
                # Каскад III: Шины A(119), B(225), C(331), D(437) -> S1(382,44), S2(382,206), S3(382,368)
                wires.append(_make_bevel_wire(260, 119, 382, 76, 314, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 225, 382, 120, 326, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 225, 382, 238, 326, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 331, 382, 282, 326, _st(buses[2])))
                wires.append(_make_bevel_wire(260, 331, 382, 400, 326, _st(buses[2])))
                wires.append(_make_bevel_wire(260, 437, 382, 444, 314, _st(buses[3])))
                # S1 -> INV1(756, 98) -> GATE I(1188, 98)
                wires.append(_make_bevel_wire(588, 98, 756, 98, 672, _st(n["S1"])))
                wires.append(_make_bevel_wire(922, 98, 1188, 98, 1055, _st(n["INV1"])))
                # S2 -> INV2(756, 219) -> GATE II(1188, 219)
                wires.append(_make_bevel_wire(588, 260, 756, 219, 672, _st(n["S2"])))
                wires.append(_make_bevel_wire(922, 219, 1188, 219, 1055, _st(n["INV2"])))
                # S3 -> GATE III(1188, 336)
                wires.append(_make_bevel_wire(588, 422, 1188, 336, 860, _st(n["S3"])))
                # Отводы КЗ от S1_raw и S2_raw (ДО инверторов!) -> КЗ [AND] (974, 436/464) -> GUARD КЗ (1188, 450)
                wires.append(_make_bevel_wire(588, 98, 974, 436, 650, _st(n["S1"], is_kz_line=(n["S1"] == 1))))
                wires.append(_make_bevel_wire(588, 260, 974, 464, 686, _st(n["S2"], is_kz_line=(n["S2"] == 1))))
                wires.append(_make_bevel_wire(1076, 450, 1188, 450, 1132, 2.0 if kz else (locked_st if locked_st is not None else 0.0)))

            return wires

        def submit_cascade(self):
            """Кнопка «ЗАМКНУТЬ КАСКАД» [SPACE]: фиксация при успехе или разряд и -5с при ошибке."""
            if self.completed or self.pending_next_cascade:
                return
            self._arm_nexus_timer()
            ev = self.evaluate()

            if ev["all_ok"]:
                self._set_flash(1.0, 1.0)
                nexus_play_sfx("logic_cascade_lock", volume=0.95, channel="sound")
                if self.cascade < 3:
                    self.pending_next_cascade = True
                    self.lock_anim_timer = 0.55
                    self.banner_title = __("КАСКАД {} ЗАФИКСИРОВАН! ЗАГРУЗКА СЛЕДУЮЩЕГО КОНТУРА...").format(["I", "II", "III"][self.cascade - 1])
                    self.banner_sub = __("Силовой затвор перещёлкнут. Приготовьтесь к следующему уровню платы.")
                    self.banner_tone = "ok"
                else:
                    self.completed = True
                    self.complete_delay = 0.65
                    self.banner_title = __("СТОЙКА B — В СЕТИ! ВСЕ 3 ЗАТВОРА РАЗБЛОКИРОВАНЫ!")
                    self.banner_sub = __("Модуль Логики синхронизирован. Срочно переходите в Коридор C!")
                    self.banner_tone = "ok"
                self._sync_store()
                return

            # Ошибка / КЗ -> разряд, тряска, штраф -5.0 сек.!
            self.errors_count += 1
            self._set_flash(2.0, 1.0)
            if not getattr(persistent, "reduce_screen_shake", False):
                self.shake_nonce += 1
            nexus_play_sfx("logic_short_circuit", volume=0.95, channel="sound")

            if ev["kz_any"]:
                self.banner_title = __("КОРОТКОЕ ЗАМЫКАНИЕ! ШТРАФ -5.0 СЕК.")
                self.banner_sub = __("Сработала защита КЗ (1)! Погасите алую линию через NOT / XOR / NAND.")
            elif self.cascade == 3:
                a_ok = ev["phase_a"]["ok"]
                b_ok = ev["phase_b"]["ok"]
                if a_ok and not b_ok:
                    self.banner_title = __("СБОЙ В ФАЗЕ B! ШТРАФ -5.0 СЕК.")
                    self.banner_sub = __("Фаза A прошла, но Фаза B провалена — переключитесь на «ФАЗА B» (Tab)!")
                elif b_ok and not a_ok:
                    self.banner_title = __("СБОЙ В ФАЗЕ A! ШТРАФ -5.0 СЕК.")
                    self.banner_sub = __("Фаза B прошла, но Фаза A провалена — проверьте «ФАЗА A» (Tab)!")
                else:
                    self.banner_title = __("ОШИБКА КОНФИГУРАЦИИ! ШТРАФ -5.0 СЕК.")
                    self.banner_sub = __("Заполните все 3 сокета и найдите нужный слот для инвертора NOT.")
            else:
                self.banner_title = __("ОШИБКА КОНФИГУРАЦИИ! ШТРАФ -5.0 СЕК.")
                self.banner_sub = __("Не все целевые затворы получили 1 — проверьте чипы и входные шины!")
            self.banner_tone = "err"

            self._sync_store()
            nexus_penalize_timer(5.0)

        def is_ready_to_finish(self):
            return self.completed and (self.complete_delay <= 0.0)

        def tick(self):
            now = _lg_time.perf_counter()
            if (
                renpy.get_screen("dev_minigame_launcher")
                or renpy.get_screen("minigame_skip_confirm")
                or renpy.get_screen("nexus_logic_guide_modal")
                or renpy.get_screen("confirm")
                or renpy.get_screen("_preferences")
                or renpy.get_screen("_accessibility")
            ):
                self._last_perf_t = now
                return

            dt = min(0.05, max(0.0, now - self._last_perf_t))
            self._last_perf_t = now

            if self.flash_alpha > 0.0:
                self.flash_alpha = max(0.0, self.flash_alpha - dt * 2.4)
            if self.alarm_banner_timer > 0.0:
                self.alarm_banner_timer = max(0.0, self.alarm_banner_timer - dt)

            if self.pending_next_cascade:
                self.lock_anim_timer -= dt
                if self.lock_anim_timer <= 0.0:
                    self.pending_next_cascade = False
                    self._load_cascade(self.cascade + 1)
                    renpy.restart_interaction()
            elif self.completed:
                self.complete_delay = max(0.0, self.complete_delay - dt)

        # --- Dev-хелперы для песочницы F9 ---
        def dev_jump_cascade(self, idx):
            self.completed = False
            self.pending_next_cascade = False
            self.lock_anim_timer = 0.0
            self.complete_delay = 0.0
            self._load_cascade(max(1, min(3, int(idx))))
            renpy.restart_interaction()

        def dev_reroll(self):
            c = self.cascade
            self.cascades[c] = _gen_cascade_1() if c == 1 else (_gen_cascade_2() if c == 2 else _gen_cascade_3())
            self.pending_next_cascade = False
            self.completed = False
            self._load_cascade(c)
            renpy.restart_interaction()

        def dev_autosolve(self):
            sol_buses, sol_slots, sol_invs = self.cascades[self.cascade]["solution"]
            if sol_buses is not None:
                self.buses = list(sol_buses)
            for k, v in sol_slots.items():
                self.slots[k] = v
            for k, v in sol_invs.items():
                self.invs[k] = v
            self.selected_chip = None
            self._sync_store()
            renpy.restart_interaction()

        def set_hover(self, chip_name, target=None):
            self.hover_chip = chip_name
            self.hover_target = target

        def clear_hover(self, chip_name, target=None):
            if target is not None:
                if self.hover_target == target:
                    self.hover_chip = None
                    self.hover_target = None
            elif self.hover_chip == chip_name:
                self.hover_chip = None
                self.hover_target = None

        def get_hover_inputs(self):
            """Возвращает текущие входные сигналы (a, b) или (v,) для наведённого сокета/инвертора."""
            if self.hover_target is None:
                return None
            kind, tid = self.hover_target
            ev = self.evaluate()
            v = ev["view"]
            buses = v["buses"]
            n = v["nodes"]

            if kind == "slot":
                if self.cascade == 1:
                    if tid == "S1":
                        return (buses[0], buses[1])
                    if tid == "S2":
                        return (buses[1], buses[2])
                elif self.cascade == 2:
                    if tid == "S1":
                        return (buses[0], buses[1])
                    if tid == "S2":
                        return (buses[2], buses[3])
                    if tid == "S3":
                        a, b = n.get("INV1"), n.get("INV2")
                        return (a, b) if (a is not None and b is not None) else None
                else:
                    if tid == "S1":
                        return (buses[0], buses[1])
                    if tid == "S2":
                        return (buses[1], buses[2])
                    if tid == "S3":
                        return (buses[2], buses[3])
            elif kind == "inv":
                if tid == "INV1":
                    val = n.get("S1")
                    return (val,) if val is not None else None
                if tid == "INV2":
                    val = n.get("S2")
                    return (val,) if val is not None else None
            return None

        def get_reference_card_state(self):
            """Возвращает (chip_name, active_inputs) для живой карточки таблицы истинности."""
            if self.hover_target is not None:
                kind, tid = self.hover_target
                if kind == "slot":
                    c = self.slots.get(tid)
                    if c in LOGIC_GATE_META:
                        return c, self.get_hover_inputs()
                elif kind == "inv":
                    c = self.invs.get(tid)
                    if c in LOGIC_GATE_META:
                        return c, self.get_hover_inputs()
                elif kind == "tray":
                    if tid in LOGIC_GATE_META:
                        return tid, None
            if self.hover_chip in LOGIC_GATE_META:
                return self.hover_chip, None
            if self.selected_chip in LOGIC_GATE_META:
                return self.selected_chip, None
            return None, None

        def get_spoiler_summary(self):
            sol_buses, sol_slots, sol_invs = self.cascades[self.cascade]["solution"]
            parts = []
            if sol_buses is not None:
                names = ["A", "B", "C", "D"]
                parts.append("Шины " + "".join("{}={}".format(names[i], sol_buses[i]) for i in range(len(sol_buses))))
            parts.append(" ".join("{}={}".format(k, v) for k, v in sorted(sol_slots.items())))
            invs_used = [k for k, v in sorted(sol_invs.items()) if v == "NOT"]
            parts.append("NOT→" + (",".join(invs_used) if invs_used else "нет"))
            return " · ".join(parts)

    # ==========================================================================
    # 60 FPS GPU-рендерер печатной платы и анимированных 45°-дорожек
    # ==========================================================================
    class NexusPCBTracesDisplayable(renpy.Displayable):

        def __init__(self, engine, width=PCB_W, height=PCB_H, **kwargs):
            super(NexusPCBTracesDisplayable, self).__init__(**kwargs)
            self.engine = engine
            self.width = int(width)
            self.height = int(height)
            self._bg_solid = Solid("#ffffff", xysize=(self.width, self.height))
            self._unit_solid = Solid("#ffffff")

        def render(self, width, height, st, at):
            eng = self.engine
            eng.tick()

            no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
            no_flash = bool(getattr(persistent, "reduce_flashes", False))
            ev = eng.evaluate()
            alert = 1.0 if ev["kz_active"] else (0.55 if eng.alarm_banner_timer > 0.0 else 0.0)
            if no_flash:
                alert *= 0.35

            rv = renpy.Render(self.width, self.height)

            # 1. Фон печатной платы
            if no_gpu:
                bg_r = renpy.render(Solid("#0b1324", xysize=(self.width, self.height)), self.width, self.height, st, at)
            else:
                bg_tf = Transform(
                    self._bg_solid,
                    mesh=True,
                    shader="custom.nexus_pcb_bg",
                    u_size=(float(self.width), float(self.height)),
                    u_alert=float(alert),
                    u_flash_mode=float(eng.flash_mode),
                    u_flash_alpha=float(eng.flash_alpha),
                )
                bg_r = renpy.render(bg_tf, self.width, self.height, st, at)
            rv.blit(bg_r, (0, 0))

            # 2. Все 45°-дорожки с живым бегущим током
            wires = eng.build_wires()
            pad = 18
            for (x0, y0, x1, y1, x2, y2, x3, y3, wstate) in wires:
                min_x = int(min(x0, x1, x2, x3)) - pad
                max_x = int(max(x0, x1, x2, x3)) + pad
                min_y = int(min(y0, y1, y2, y3)) - pad
                max_y = int(max(y0, y1, y2, y3)) + pad
                bw = max(8, max_x - min_x)
                bh = max(8, max_y - min_y)

                if no_gpu:
                    c_map = {0: "#2a3e5e", 1: "#6ce0ff", 2: "#ff5448", 3: "#7ce8a8"}
                    col = c_map.get(int(round(wstate)), "#2a3e5e")
                    # Упрощённые ортогональные отрезки для fallback без GPU-шейдеров
                    pts = [(x0, y0), (x1, y1), (x2, y2), (x3, y3)]
                    for i in range(3):
                        ax, ay = pts[i]
                        bx, by = pts[i + 1]
                        rx = int(min(ax, bx))
                        ry = int(min(ay, by))
                        rw = max(4, int(abs(bx - ax)))
                        rh = max(4, int(abs(by - ay)))
                        sr = renpy.render(Solid(col, xysize=(rw, rh)), rw, rh, st, at)
                        rv.blit(sr, (rx, ry))
                else:
                    wire_tf = Transform(
                        Solid("#ffffff", xysize=(bw, bh)),
                        mesh=True,
                        shader="custom.nexus_pcb_wire3",
                        u_size=(float(bw), float(bh)),
                        u_p0=(float(x0 - min_x), float(y0 - min_y)),
                        u_p1=(float(x1 - min_x), float(y1 - min_y)),
                        u_p2=(float(x2 - min_x), float(y2 - min_y)),
                        u_p3=(float(x3 - min_x), float(y3 - min_y)),
                        u_state=float(wstate),
                        u_no_flash=1.0 if no_flash else 0.0,
                    )
                    wr = renpy.render(wire_tf, bw, bh, st, at)
                    rv.blit(wr, (min_x, min_y))

            if not no_gpu:
                renpy.redraw(self, 0)
            return rv

        def visit(self):
            return [self._bg_solid, self._unit_solid]


    # ==========================================================================
    # Публичный API Модуля Логики (совместимость с 5.3-corridor-beta.rpy и F9)
    # ==========================================================================
    def ch5_logic_init():
        global _ch5_logic_engine
        _ch5_logic_engine = NexusLogicBoardEngine()
        return _ch5_logic_engine

    def ch5_logic_get_engine():
        global _ch5_logic_engine
        if _ch5_logic_engine is None:
            _ch5_logic_engine = NexusLogicBoardEngine()
        return _ch5_logic_engine

    def ch5_logic_dev_jump(cascade_idx):
        ch5_logic_get_engine().dev_jump_cascade(cascade_idx)

    def ch5_logic_dev_reroll():
        ch5_logic_get_engine().dev_reroll()

    def ch5_logic_dev_autosolve():
        ch5_logic_get_engine().dev_autosolve()

    # Несохраняемый буфер паузы 150с таймера на время открытого окна справочника вентилей
    _nexus_logic_guide_paused_rem = None

    def nexus_logic_guide_on_show():
        """Открывает справочник вентилей и безопасно ставит 150с таймер «Нексуса» на паузу."""
        global _nexus_logic_guide_paused_rem
        try:
            ui_sfx_play("panel_open")
        except Exception:
            pass
        if _nexus_logic_guide_paused_rem is None and getattr(store, "ch5_satellite_timer_active", False):
            try:
                dur = max(1.0, float(getattr(store, "ch5_satellite_timer_duration", getattr(store, "NEXUS_TIMER_DURATION", 150.0))))
                elapsed = renpy.time.time() - float(getattr(store, "ch5_satellite_timer_start", renpy.time.time()))
                _nexus_logic_guide_paused_rem = max(0.5, dur - elapsed)
                store.ch5_satellite_timer_active = False
            except Exception:
                _nexus_logic_guide_paused_rem = None

    def nexus_logic_guide_on_hide():
        """Возобновляет 150с таймер «Нексуса» с точного остатка после закрытия справочника."""
        global _nexus_logic_guide_paused_rem
        if _nexus_logic_guide_paused_rem is not None:
            try:
                dur = max(1.0, float(getattr(store, "ch5_satellite_timer_duration", getattr(store, "NEXUS_TIMER_DURATION", 150.0))))
                store.ch5_satellite_timer_start = renpy.time.time() - (dur - _nexus_logic_guide_paused_rem)
                store.ch5_satellite_timer_active = True
            except Exception:
                pass
        _nexus_logic_guide_paused_rem = None

    def nexus_logic_guide_is_timer_paused():
        return _nexus_logic_guide_paused_rem is not None


# ==============================================================================
# Вспомогательные компоненты платы (Шина, 2-PIN сокет, 1-PIN слот, Затвор, Чип)
# ==============================================================================

screen _nexus_logic_bus(eng, idx, label_txt, xpos_val, ypos_val, val, locked):
    $ _is_on = (val == 1)
    $ _border = "#7ad4ffdd" if _is_on else "#385278aa"
    $ _bg = "#132948ee" if _is_on else "#0b1426ee"
    $ _val_col = "#8ae4ff" if _is_on else "#7a94b8"

    button:
        xpos xpos_val
        ypos ypos_val
        xysize (BUS_W, BUS_H)
        padding (0, 0)
        background Solid(_border)
        hover_background Solid("#9ce0ffff" if not locked else _border)
        action (Function(eng.toggle_bus, idx) if not locked else NullAction())
        mouse (None if not locked else "default")

        frame:
            background Solid(_bg)
            padding (12, 8)
            margin (2, 2)
            xfill True
            yfill True

            hbox:
                xfill True
                yalign 0.5
                spacing 8

                hbox:
                    spacing 6
                    yalign 0.5
                    if locked:
                        add Transform("gui/minigames/logic/ic_lock.png", xysize=(18, 18), matrixcolor=TintMatrix("#8ea8cc")) yalign 0.5
                    text label_txt font UI_FONT_BOLD size 16 color NEXUS_TEXT_PRIMARY yalign 0.5 substitute False
                    text (": {}".format(val)) font UI_FONT_BOLD size 18 color _val_col yalign 0.5 substitute False

                # Визуальный тумблер-переключатель справа
                frame:
                    xalign 1.0
                    yalign 0.5
                    xysize (54, 26)
                    background Solid("#1c3658" if _is_on else "#0f1a30")
                    padding (3, 3)
                    fixed:
                        xfill True
                        yfill True
                        frame:
                            xysize (22, 20)
                            xalign (1.0 if _is_on else 0.0)
                            yalign 0.5
                            background Solid("#7ce0ff" if _is_on else ("#485e80" if locked else "#5b769e"))
                            padding (0, 0)


screen _nexus_logic_socket_2pin(eng, sock_id, xpos_val, ypos_val, chip_name, out_val):
    $ _has = (chip_name is not None)
    $ _meta = LOGIC_GATE_META[chip_name] if _has else None
    $ _sel_compat = (eng.selected_chip is not None and LOGIC_GATE_META[eng.selected_chip]["pins"] == 2)
    $ _border = _meta["color"] if _has else ("#7ad4ffee" if _sel_compat else "#436088bb")
    $ _bg = _meta["bg"] if _has else ("#142948e8" if _sel_compat else "#0b1426dc")

    button:
        xpos xpos_val
        ypos ypos_val
        xysize (SOCK_W, SOCK_H)
        padding (0, 0)
        background Solid(_border)
        hover_background Solid("#ffffffdd")
        action Function(eng.click_socket, sock_id, False, False)
        alternate Function(eng.click_socket, sock_id, False, True)

        frame:
            background Solid(_bg)
            margin (2, 2)
            padding (12, 8)
            xfill True
            yfill True

            if _has:
                vbox:
                    xfill True
                    yfill True
                    spacing 2

                    hbox:
                        xfill True
                        text chip_name font UI_FONT_BOLD size 18 color _meta["color"] substitute False
                        $ _oc = "#7ce8a8" if out_val == 1 else "#8ba3c4"
                        text (__("ВЫХ: {}").format(out_val if out_val is not None else "?")) font UI_FONT_BOLD size 13 color _oc xalign 1.0 yalign 0.5 substitute False

                    add Transform(_meta["icon"], xysize=(86, 48), matrixcolor=TintMatrix(_meta["color"])) xalign 0.5

                    text _meta["formula"] font UI_FONT_SEMIBOLD size 12 color NEXUS_TEXT_SECONDARY xalign 0.5 substitute False
            else:
                vbox:
                    align (0.5, 0.5)
                    spacing 4
                    text (__("СОКЕТ {}").format(sock_id)) font UI_FONT_BOLD size 15 color (NEXUS_ACCENT_CYAN if _sel_compat else NEXUS_TEXT_MUTED) xalign 0.5 substitute False
                    text (__("ВСТАВИТЬ {}").format(eng.selected_chip) if _sel_compat else __("2-PIN ПУСТО")) font UI_FONT_MEDIUM size 13 color (NEXUS_ACCENT_GOLD if _sel_compat else "#5e789c") xalign 0.5 substitute False


screen _nexus_logic_inv_bay(eng, inv_id, xpos_val, ypos_val, chip_name, out_val):
    $ _has = (chip_name == "NOT")
    $ _sel_not = (eng.selected_chip == "NOT")
    $ _border = "#c48bffff" if _has else ("#b47effcc" if _sel_not else "#6a4c9e99")
    $ _bg = "#281744f0" if _has else ("#1d1434e8" if _sel_not else "#110f24d4")

    button:
        xpos xpos_val
        ypos ypos_val
        xysize (INV_W, INV_H)
        padding (0, 0)
        background Solid(_border)
        hover_background Solid("#e0bcffff")
        action Function(eng.click_socket, inv_id, True, False)
        alternate Function(eng.click_socket, inv_id, True, True)

        frame:
            background Solid(_bg)
            margin (2, 2)
            padding (10, 6)
            xfill True
            yfill True

            if _has:
                vbox:
                    xfill True
                    yfill True
                    spacing 1
                    hbox:
                        xfill True
                        text "NOT" font UI_FONT_BOLD size 15 color "#d7adff" substitute False
                        $ _oc = "#7ce8a8" if out_val == 1 else "#9aa8c4"
                        text ("→ {}".format(out_val if out_val is not None else "?")) font UI_FONT_BOLD size 13 color _oc xalign 1.0 yalign 0.5 substitute False
                    add Transform("gui/minigames/logic/gate_not.png", xysize=(76, 42), matrixcolor=TintMatrix("#d2a4ff")) xalign 0.5
            else:
                vbox:
                    align (0.5, 0.5)
                    spacing 6
                    text __("МОСТ (1-PIN)") font UI_FONT_BOLD size 13 color ("#e2c2ff" if _sel_not else "#aa92d4") xalign 0.5 substitute False
                    hbox:
                        xalign 0.5
                        spacing 8
                        for _dash_i in range(6):
                            add Solid("#d2a4ff" if out_val == 1 else "#6c5994", xsize=12, ysize=3)
                    text __("Клик: вставить NOT") font UI_FONT_BODY size 11 color "#b29ed8" xalign 0.5 substitute False


screen _nexus_logic_output_gate(title_txt, xpos_val, ypos_val, val_view, dual_phase=False, val_a=None, val_b=None):
    $ _all_ok = (val_a == 1 and val_b == 1) if dual_phase else (val_view == 1)
    $ _border = "#7ce8a8ee" if _all_ok else ("#ffdf78cc" if (dual_phase and (val_a == 1 or val_b == 1)) else "#466288bb")
    $ _bg = "#102c24ee" if _all_ok else "#0c162aee"
    $ _st_txt = __("ОТКРЫТ") if _all_ok else __("ЗАКРЫТ")
    $ _st_col = "#7ce8a8" if _all_ok else "#9ab4d4"

    frame:
        xpos xpos_val
        ypos ypos_val
        xysize (GATE_W, GATE_H)
        background Solid(_border)
        padding (2, 2)

        frame:
            background Solid(_bg)
            padding (16, 10)
            xfill True
            yfill True

            vbox:
                yalign 0.5
                spacing 8
                xfill True

                hbox:
                    xfill True
                    text title_txt font UI_FONT_BOLD size 17 color NEXUS_TEXT_PRIMARY substitute False
                    text _st_txt font UI_FONT_BOLD size 16 color _st_col xalign 1.0 substitute False

                if dual_phase:
                    hbox:
                        spacing 16
                        hbox:
                            spacing 6
                            yalign 0.5
                            frame:
                                xysize (12, 12)
                                yalign 0.5
                                background Solid("#7ce8a8" if val_a == 1 else "#ff6458")
                                padding (0, 0)
                            text (__("ФАЗА A: {}").format(val_a if val_a is not None else "0")) font UI_FONT_SEMIBOLD size 13 color ("#a8f4c4" if val_a == 1 else "#ff9a90") substitute False
                        hbox:
                            spacing 6
                            yalign 0.5
                            frame:
                                xysize (12, 12)
                                yalign 0.5
                                background Solid("#7ce8a8" if val_b == 1 else "#ff6458")
                                padding (0, 0)
                            text (__("ФАЗА B: {}").format(val_b if val_b is not None else "0")) font UI_FONT_SEMIBOLD size 13 color ("#a8f4c4" if val_b == 1 else "#ff9a90") substitute False
                else:
                    hbox:
                        spacing 8
                        yalign 0.5
                        frame:
                            xysize (12, 12)
                            yalign 0.5
                            background Solid("#7ce8a8" if val_view == 1 else "#43597a")
                            padding (0, 0)
                        text (__("СИГНАЛ: {}  (НУЖНО 1)").format(val_view if val_view is not None else "0")) font UI_FONT_MEDIUM size 13 color ("#a8f4c4" if val_view == 1 else NEXUS_TEXT_MUTED) substitute False


screen _nexus_logic_kz_guard(xpos_val, ypos_val, kz_val, dual_phase=False, kz_a=0, kz_b=0):
    $ _fault = (kz_a == 1 or kz_b == 1) if dual_phase else (kz_val == 1)
    $ _border = "#ff4e42ff" if _fault else "#b84440bb"
    $ _bg = "#3c1014f2" if _fault else "#1c1018ee"

    frame:
        xpos xpos_val
        ypos ypos_val
        xysize (GATE_W, 88)
        background Solid(_border)
        padding (2, 2)

        frame:
            background Solid(_bg)
            padding (14, 10)
            xfill True
            yfill True

            hbox:
                spacing 12
                yalign 0.5
                xfill True

                add Transform("gui/minigames/logic/ic_hazard.png", xysize=(34, 34), matrixcolor=TintMatrix("#ff5a4e" if _fault else "#d96a62")) yalign 0.5

                vbox:
                    spacing 4
                    yalign 0.5
                    xfill True
                    text __("ЗАЩИТА ОТ КЗ") font UI_FONT_BOLD size 15 color ("#ff9c94" if _fault else "#e89892") substitute False
                    if _fault:
                        text __("1 · ПЕРЕГРУЗКА!") font UI_FONT_BOLD size 16 color "#ff5448" substitute False
                    else:
                        text __("0 · БЕЗОПАСНО") font UI_FONT_BOLD size 15 color "#7ce8a8" substitute False


screen _nexus_logic_kz_node(xpos_val, ypos_val, kz_val):
    frame:
        xpos xpos_val
        ypos ypos_val
        xysize (KZ_BOX_W, KZ_BOX_H)
        background Solid("#ff5448ff" if kz_val else "#9e403ccc")
        padding (2, 2)
        frame:
            background Solid("#381014f0" if kz_val else "#1b1018ee")
            padding (6, 4)
            xfill True
            yfill True
            vbox:
                align (0.5, 0.5)
                spacing 2
                text __("КЗ · AND") font UI_FONT_BOLD size 13 color ("#ff867c" if kz_val else "#d88a84") xalign 0.5 substitute False
                text ("1 & 1 → {}".format(kz_val)) font UI_FONT_BOLD size 12 color ("#ff5448" if kz_val else "#9eb0c8") xalign 0.5 substitute False


screen _nexus_logic_guide_launcher(eng, width=362):
    button:
        xysize (width, 144)
        padding (0, 0)
        background Solid(NEXUS_BORDER_CYAN)
        hover_background Solid("#ffffffdd")
        hover_sound UI_SFX_HOVER
        activate_sound UI_SFX_CLICK
        action Show("nexus_logic_guide_modal", eng=eng)

        frame:
            background Solid("#11223ef0")
            margin (2, 2)
            padding (14, 10)
            xfill True
            yfill True

            vbox:
                xysize (width - 32, 120)
                yalign 0.5
                spacing 7

                hbox:
                    xysize (width - 32, 26)
                    yalign 0.5

                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_info.png" at ui_icon_tf(18, NEXUS_ACCENT_CYAN)
                        text _("СПРАВОЧНИК ВЕНТИЛЕЙ"):
                            font UI_FONT_BOLD
                            size 14
                            color NEXUS_ACCENT_CYAN
                            yalign 0.5

                    frame:
                        xalign 1.0
                        yalign 0.5
                        background Solid(NEXUS_ACCENT_GOLD)
                        padding (1, 1)
                        frame:
                            background Solid("#2c2411ee")
                            padding (7, 2)
                            text "[H]" font UI_FONT_BOLD size 12 color NEXUS_ACCENT_GOLD substitute False

                text _("Открыть таблицы истинности AND, OR, XOR, NOT, NAND и правила КЗ."):
                    font UI_FONT_BODY
                    size 13
                    color NEXUS_TEXT_PRIMARY
                    xsize (width - 32)

                text _("ПКМ по сокету — вернуть чип в лоток."):
                    font UI_FONT_BODY
                    size 12
                    color NEXUS_TEXT_MUTED
                    xsize (width - 32)


screen _nexus_logic_guide_gate_card(chip_name, eng=None):
    $ _rm = LOGIC_GATE_META[chip_name]
    $ _in_tray = (eng is not None and chip_name in eng.get_tray_chips())
    $ _is_sel = (eng is not None and eng.selected_chip == chip_name)
    $ _loc = eng.find_chip_location(chip_name) if (eng is not None and _in_tray) else None
    $ _card_bord = "#ffffff" if _is_sel else (_rm["color"] if (_in_tray or eng is None) else "#2d3f5e99")
    $ _card_bg = _rm["bg_sel"] if _is_sel else (_rm["bg"] if (_in_tray or eng is None) else "#0b1222e6")
    $ _cell_w = 124 if _rm["pins"] == 2 else 256

    frame:
        xysize (554, 172)
        background Solid(_card_bord)
        padding (2, 2)

        frame:
            xysize (550, 168)
            background Solid(_card_bg)
            padding (14, 10)

            vbox:
                xysize (522, 148)
                spacing 8

                # Шапка карточки: иконка, имя, клавиша, формула и статус в текущем лотке
                hbox:
                    xysize (522, 42)
                    yalign 0.5

                    hbox:
                        spacing 10
                        yalign 0.5
                        add Transform(_rm["icon"], xysize=(64, 36), matrixcolor=TintMatrix(_rm["color"])) yalign 0.5

                        vbox:
                            spacing 1
                            yalign 0.5
                            hbox:
                                spacing 8
                                yalign 0.5
                                text chip_name font UI_FONT_BOLD size 18 color _rm["color"] substitute False
                                text ("[" + _rm["key"] + "]") font UI_FONT_BOLD size 12 color NEXUS_TEXT_MUTED yalign 0.5 substitute False
                            text renpy.translate_string(_rm["short_ru"]) font UI_FONT_SEMIBOLD size 13 color NEXUS_TEXT_PRIMARY substitute False

                    vbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 3
                        text _rm["formula"] font UI_FONT_BOLD size 13 color _rm["color"] xalign 1.0 substitute False
                        if eng is not None:
                            if _is_sel:
                                text __("ВЫБРАН") font UI_FONT_BOLD size 11 color "#ffffff" xalign 1.0 substitute False
                            elif _loc is not None:
                                text (__("В {}").format(_loc)) font UI_FONT_BOLD size 11 color NEXUS_ACCENT_CYAN xalign 1.0 substitute False
                            elif _in_tray:
                                text __("В ЛОТКЕ") font UI_FONT_BOLD size 11 color NEXUS_ACCENT_OK xalign 1.0 substitute False
                            else:
                                text __("НЕ В ЛОТКЕ") font UI_FONT_MEDIUM size 11 color "#647a9c" xalign 1.0 substitute False

                # Таблица истинности со строго фиксированной шириной ячеек (без xfill в hbox)
                hbox:
                    xysize (522, 36)
                    spacing 8

                    for _row in _rm["truth_rows"]:
                        if _rm["pins"] == 2:
                            $ _r_is_one = (_row[2] == 1)
                            $ _r_txt = "{} + {} → {}".format(_row[0], _row[1], _row[2])
                        else:
                            $ _r_is_one = (_row[1] == 1)
                            $ _r_txt = "{} → {}".format(_row[0], _row[1])
                        $ _r_bord = _rm["color"] if _r_is_one else "#2b3f6088"
                        $ _r_bg = _rm["bg_sel"] if _r_is_one else "#091122dd"
                        $ _r_fg = "#ffffff" if _r_is_one else "#9ab2d2"

                        frame:
                            xysize (_cell_w, 34)
                            background Solid(_r_bord)
                            padding (1, 1)
                            frame:
                                xysize (_cell_w - 2, 32)
                                background Solid(_r_bg)
                                padding (4, 4)
                                text _r_txt font UI_FONT_BOLD size 13 color _r_fg align (0.5, 0.5) substitute False

                text renpy.translate_string(_rm["desc_ru"]):
                    font UI_FONT_BODY
                    size 13
                    color NEXUS_TEXT_SECONDARY
                    xsize 522


screen nexus_logic_guide_modal(eng=None):
    modal True
    zorder 240

    on "show" action Function(nexus_logic_guide_on_show)
    on "hide" action Function(nexus_logic_guide_on_hide)

    key "K_ESCAPE" action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
    key "K_h" action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
    key "K_F1" action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
    key "K_SPACE" action NullAction()
    key "K_RETURN" action NullAction()
    key "K_KP_ENTER" action NullAction()

    # Затемнённый фон + закрытие кликом вне окна (mouse "default" — без руки на пустом фоне)
    add Solid("#050b18cc")
    button:
        style "empty"
        xfill True
        yfill True
        mouse "default"
        action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]

    fixed:
        align (0.5, 0.5)
        xysize (1180, 716)

        frame:
            xysize (1180, 716)
            background Solid(NEXUS_BORDER_CYAN)
            padding (2, 2)

            frame:
                xysize (1176, 712)
                background Solid(NEXUS_PANEL_BG)
                padding (26, 20)

                vbox:
                    xysize (1124, 672)
                    spacing 12

                    # 1. Шапка окна справочника
                    hbox:
                        xysize (1124, 48)
                        yalign 0.5

                        hbox:
                            spacing 12
                            yalign 0.5
                            add "gui/icons/ic_info.png" at ui_icon_tf(26, NEXUS_ACCENT_CYAN)
                            vbox:
                                spacing 2
                                text _("СПРАВОЧНИК ЛОГИЧЕСКИХ ВЕНТИЛЕЙ"):
                                    font UI_FONT_DISPLAY_BOLD
                                    size 22
                                    color NEXUS_TEXT_PRIMARY
                                if nexus_logic_guide_is_timer_paused():
                                    text _("Аварийный таймер «Нексуса» поставлен на паузу на время чтения справочника."):
                                        font UI_FONT_MEDIUM
                                        size 13
                                        color NEXUS_ACCENT_GOLD
                                else:
                                    text _("Яркие ячейки показывают комбинации, дающие 1; подсвечены чипы текущего лотка."):
                                        font UI_FONT_MEDIUM
                                        size 13
                                        color NEXUS_TEXT_SECONDARY

                        button:
                            xalign 1.0
                            yalign 0.5
                            style "nexus_exit_btn"
                            action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
                            text __("ЗАКРЫТЬ [ESC]") style "nexus_exit_btn_text" substitute False

                    # 2. Ряд 1: AND | OR
                    hbox:
                        xysize (1124, 172)
                        spacing 16
                        use _nexus_logic_guide_gate_card("AND", eng)
                        use _nexus_logic_guide_gate_card("OR", eng)

                    # 3. Ряд 2: XOR | NAND
                    hbox:
                        xysize (1124, 172)
                        spacing 16
                        use _nexus_logic_guide_gate_card("XOR", eng)
                        use _nexus_logic_guide_gate_card("NAND", eng)

                    # 4. Ряд 3: NOT | Памятка по правилам платы и КЗ
                    hbox:
                        xysize (1124, 172)
                        spacing 16
                        use _nexus_logic_guide_gate_card("NOT", eng)

                        frame:
                            xysize (554, 172)
                            background Solid("#b84440cc")
                            padding (2, 2)

                            frame:
                                xysize (550, 168)
                                background Solid("#191220f2")
                                padding (14, 10)

                                vbox:
                                    xysize (522, 148)
                                    spacing 7

                                    hbox:
                                        spacing 10
                                        yalign 0.5
                                        add Transform("gui/minigames/logic/ic_hazard.png", xysize=(22, 22), matrixcolor=TintMatrix("#ff6e64")) yalign 0.5
                                        text _("ПРАВИЛА ПЛАТЫ И ЗАЩИТЫ КЗ"):
                                            font UI_FONT_BOLD
                                            size 16
                                            color "#ff9c94"

                                    text _("• 2-PIN сокеты: AND, OR, XOR, NAND · фиолетовый 1-PIN слот: только NOT."):
                                        font UI_FONT_BODY
                                        size 13
                                        color NEXUS_TEXT_PRIMARY
                                        xsize 522

                                    text _("• Защита КЗ (AND): если обе красные ветки = 1 одновременно, будет перегрузка (-5 сек.)."):
                                        font UI_FONT_BODY
                                        size 13
                                        color NEXUS_TEXT_PRIMARY
                                        xsize 522

                                    text _("• Фаза A / B (Tab): на сложных каскадах схема должна сработать в обеих фазах."):
                                        font UI_FONT_BODY
                                        size 13
                                        color NEXUS_TEXT_PRIMARY
                                        xsize 522

                                    text _("Управление: 1–4 шины · Q–T чипы · ПКМ снять чип · Space замкнуть каскад."):
                                        font UI_FONT_MEDIUM
                                        size 12
                                        color NEXUS_TEXT_MUTED
                                        xsize 522

                    # 5. Футер с кнопкой закрытия
                    hbox:
                        xysize (1124, 44)
                        button:
                            xalign 0.5
                            yalign 0.5
                            xysize (360, 44)
                            padding (0, 0)
                            background Solid(NEXUS_BORDER_CYAN)
                            hover_background Solid("#ffffff")
                            hover_sound UI_SFX_HOVER
                            activate_sound UI_SFX_CLICK
                            action [Function(ui_sfx_play, "panel_close"), Hide("nexus_logic_guide_modal")]
                            frame:
                                background Solid("#132948f5")
                                margin (2, 2)
                                xfill True
                                yfill True
                                text __("ЗАКРЫТЬ СПРАВОЧНИК [H / ESC]") font UI_FONT_BOLD size 15 color NEXUS_TEXT_PRIMARY align (0.5, 0.5) substitute False


# ==============================================================================
# Главный экран Модуля Логики Коридора B (сохраняет имя `ch5_lever_puzzle_screen`)
# ==============================================================================

screen ch5_lever_puzzle_screen():
    modal True
    zorder 120

    $ _eng = ch5_logic_get_engine()
    default _pcb_disp = None
    if _pcb_disp is None or _pcb_disp.engine is not _eng:
        $ _pcb_disp = NexusPCBTracesDisplayable(_eng, width=PCB_W, height=PCB_H)

    # Лёгкий тик для проверки 150с таймера и чистого завершения после 3-го каскада
    timer 0.08 repeat True action [
        If(getattr(store, "ch5_satellite_timer_active", False), Function(ch5_check_timer_and_jump), NullAction()),
        If(
            renpy.get_screen("nexus_logic_guide_modal") or renpy.get_screen("minigame_skip_confirm"),
            NullAction(),
            If(_eng.is_ready_to_finish(), Return("solved"), Function(renpy.restart_interaction)),
        ),
    ]

    # Горячие клавиши управления платой
    key "K_ESCAPE" action Return("abort")
    key "game_menu" action Return("abort")
    key "K_h" action Show("nexus_logic_guide_modal", eng=_eng)
    key "K_F1" action Show("nexus_logic_guide_modal", eng=_eng)
    key "K_SPACE" action Function(_eng.submit_cascade)
    key "K_RETURN" action Function(_eng.submit_cascade)
    key "K_KP_ENTER" action Function(_eng.submit_cascade)
    key "K_TAB" action Function(_eng.toggle_phase)
    key "K_1" action Function(_eng.toggle_bus, 0)
    key "K_2" action Function(_eng.toggle_bus, 1)
    key "K_3" action Function(_eng.toggle_bus, 2)
    key "K_4" action Function(_eng.toggle_bus, 3)
    key "K_q" action Function(_eng.select_tray_chip, "AND")
    key "K_w" action Function(_eng.select_tray_chip, "OR")
    key "K_e" action Function(_eng.select_tray_chip, "XOR")
    key "K_r" action Function(_eng.select_tray_chip, "NOT")
    key "K_t" action Function(_eng.select_tray_chip, "NAND")

    $ _ev = _eng.evaluate()
    $ _view = _ev["view"]
    $ _t_act, _t_rem, _t_dur, _t_rat = nexus_get_timer_state()
    $ _alert_lvl = (1.0 - _t_rat) if _t_act else 0.14
    $ _no_shake = bool(getattr(persistent, "reduce_screen_shake", False))

    use nexus_terminal_backdrop(alert_level=_alert_lvl)

    # Главный корпус промышленного терминала «Нексус»
    fixed:
        align (0.5, 0.54)
        xysize (1540, 864)
        id ("nexus_logic_body_" + str(_eng.shake_nonce))
        at (nexus_panel_shake_tf if (_eng.shake_nonce > 0 and not _no_shake) else nexus_identity_tf)

        frame:
            background Solid(NEXUS_BORDER_CYAN)
            padding (2, 2)
            xfill True
            yfill True

            frame:
                background Solid(NEXUS_PANEL_BG)
                padding (28, 18)
                xfill True
                yfill True

                vbox:
                    spacing 10
                    xysize (1480, 824)

                    # --- 1. Верхняя шапка пульта ---
                    hbox:
                        xysize (1480, 54)
                        yalign 0.5

                        vbox:
                            spacing 2
                            text _("МОДУЛЬ ЛОГИКИ · КОРИДОР B  //  СИГНАЛЬНАЯ ПЛАТА"):
                                font UI_FONT_DISPLAY_BOLD
                                size 26
                                color NEXUS_TEXT_PRIMARY
                            text _("ВСТАВЬТЕ МИКРОЧИПЫ И ЗАПИТАЙТЕ ЗАТВОРЫ — ОШИБКА ЗАМЫКАНИЯ: -5 СЕК."):
                                font UI_FONT_MEDIUM
                                size 13
                                color NEXUS_TEXT_MUTED

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 10

                            # Индикаторы 3 каскадов
                            for _ci, _cname in ((1, __("КАСКАД I")), (2, __("КАСКАД II")), (3, __("КАСКАД III"))):
                                $ _cdone = (_eng.cascade > _ci) or _eng.completed
                                $ _cact = (_eng.cascade == _ci and not _eng.completed)
                                $ _cbord = "#7ce8a8cc" if _cdone else (NEXUS_ACCENT_GOLD if _cact else NEXUS_BORDER_DIM)
                                $ _cbg = "#112b22ee" if _cdone else ("#2c2411ee" if _cact else "#0d162aee")
                                $ _ctxt = (_cname + " · OK") if _cdone else _cname
                                frame:
                                    background Solid(_cbord)
                                    padding (1, 1)
                                    frame:
                                        background Solid(_cbg)
                                        padding (14, 7)
                                        text _ctxt font UI_FONT_BOLD size 14 color _cbord substitute False

                            button:
                                style "nexus_skip_btn"
                                action Show(
                                    "minigame_skip_confirm",
                                    title=_("Коридор B: Модуль Логики"),
                                    desc=_("Все три логических каскада стойки B будут замкнуты автоматически, и вы сможете сразу бежать в Коридор C."),
                                    confirm_action=[Function(minigame_skip_consume_confirm), Hide("minigame_skip_confirm"), Return("skipped")],
                                    extra_note=_("На аварийном таймере «Нексуса» останется ровно 70 секунд для запуска генератора в Коридоре C."),
                                )
                                hbox:
                                    spacing 7
                                    yalign 0.5
                                    add "gui/icons/ic_skip.png" at ui_icon_tf(16, NEXUS_ACCENT_GOLD)
                                    text __("ПРОПУСТИТЬ") style "nexus_skip_btn_text" substitute False

                            button:
                                style "nexus_exit_btn"
                                action Return("abort")
                                text __("ОТОЙТИ [ESC]") style "nexus_exit_btn_text" substitute False

                    # --- 2. Компактная информационно-тревожная строка состояния (фиксированная высота — без прыжков платы) ---
                    $ _b_col = NEXUS_ACCENT_OK if _eng.banner_tone == "ok" else (NEXUS_ACCENT_ERR if _eng.banner_tone == "err" else (NEXUS_ACCENT_WARN if _eng.banner_tone == "warn" else NEXUS_ACCENT_CYAN))
                    $ _b_bg = "#102a20ee" if _eng.banner_tone == "ok" else ("#321116f0" if _eng.banner_tone == "err" else ("#281e10ee" if _eng.banner_tone == "warn" else "#0f1c34ee"))

                    frame:
                        background Solid(_b_col)
                        padding (1, 1)
                        xysize (1480, 58)
                        frame:
                            background Solid(_b_bg)
                            padding (16, 6)
                            xysize (1478, 56)
                            vbox:
                                xsize 1446
                                yalign 0.5
                                spacing 2
                                text _eng.banner_title font UI_FONT_BOLD size 14 color _b_col xsize 1446 substitute False
                                text _eng.banner_sub font UI_FONT_BODY size 13 color NEXUS_TEXT_PRIMARY xsize 1446 substitute False

                    # --- 3. Главная рабочая область печатной платы (1480 × 520) ---
                    frame:
                        background Solid("#4a74a888")
                        padding (1, 1)
                        xysize (PCB_W + 2, PCB_H + 2)
                        xalign 0.5

                        fixed:
                            xysize (PCB_W, PCB_H)

                            # Слой 0 + 1: GPU-подложка и 60 FPS дорожки с бегущим током
                            add _pcb_disp

                            # Слой 2: Верхний контрол левой колонки (Переключатель Фазы A/B или заголовок шин)
                            if _eng.cascade == 3:
                                frame:
                                    xpos 34
                                    ypos 16
                                    xysize (BUS_W, 44)
                                    background Solid("#6aaee8cc")
                                    padding (2, 2)
                                    hbox:
                                        xfill True
                                        yfill True
                                        button:
                                            xsize 111
                                            yfill True
                                            background Solid("#1d4578ff" if _eng.phase == "A" else "#0b1426ee")
                                            hover_background Solid("#265896ff")
                                            action Function(_eng.set_phase, "A")
                                            text __("ФАЗА A") font UI_FONT_BOLD size 15 color ("#ffffff" if _eng.phase == "A" else NEXUS_TEXT_MUTED) align (0.5, 0.5) substitute False
                                        button:
                                            xsize 111
                                            yfill True
                                            background Solid("#1d4578ff" if _eng.phase == "B" else "#0b1426ee")
                                            hover_background Solid("#265896ff")
                                            action Function(_eng.set_phase, "B")
                                            text __("ФАЗА B") font UI_FONT_BOLD size 15 color ("#ffffff" if _eng.phase == "B" else NEXUS_TEXT_MUTED) align (0.5, 0.5) substitute False
                            else:
                                frame:
                                    xpos 34
                                    ypos 18
                                    xysize (BUS_W, 38)
                                    background Solid("#111e38dd")
                                    padding (10, 6)
                                    text __("ВХОДНЫЕ ШИНЫ (1–4)") font UI_FONT_BOLD size 13 color NEXUS_ACCENT_CYAN align (0.5, 0.5) substitute False

                            # Входные шины и топология каждого каскада
                            if _eng.cascade == 1:
                                $ _b1 = _view["buses"]
                                $ _n1 = _view["nodes"]
                                $ _g1 = _view["gates"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 89, _b1[0], _eng.is_bus_locked(0))
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 229, _b1[1], _eng.is_bus_locked(1))
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 369, _b1[2], _eng.is_bus_locked(2))

                                use _nexus_logic_socket_2pin(_eng, "S1", 446, 102, _eng.slots["S1"], _n1["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 446, 310, _eng.slots["S2"], _n1["S2"])
                                use _nexus_logic_inv_bay(_eng, "INV1", 816, 117, _eng.invs["INV1"], _n1["INV1"])

                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 110, _g1["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 318, _g1["G2"])

                            elif _eng.cascade == 2:
                                $ _b2 = _view["buses"]
                                $ _n2 = _view["nodes"]
                                $ _g2 = _view["gates"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 88, _b2[0], _eng.is_bus_locked(0))
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 194, _b2[1], _eng.is_bus_locked(1))
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 300, _b2[2], _eng.is_bus_locked(2))
                                use _nexus_logic_bus(_eng, 3, __("ШИНА D"), 34, 406, _b2[3], _eng.is_bus_locked(3))

                                use _nexus_logic_socket_2pin(_eng, "S1", 364, 88, _eng.slots["S1"], _n2["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 364, 314, _eng.slots["S2"], _n2["S2"])
                                use _nexus_logic_inv_bay(_eng, "INV1", 654, 103, _eng.invs["INV1"], _n2["INV1"])
                                use _nexus_logic_inv_bay(_eng, "INV2", 654, 329, _eng.invs["INV2"], _n2["INV2"])
                                use _nexus_logic_socket_2pin(_eng, "S3", 908, 180, _eng.slots["S3"], _n2["S3"])

                                use _nexus_logic_kz_node(962, 412, _view["kz"])
                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 50, _g2["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 188, _g2["G2"])
                                use _nexus_logic_kz_guard(1188, 400, _view["kz"])

                            else:
                                $ _b3 = _view["buses"]
                                $ _n3 = _view["nodes"]
                                $ _pa = _ev["phase_a"]
                                $ _pb = _ev["phase_b"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 88, _b3[0], True)
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 194, _b3[1], True)
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 300, _b3[2], True)
                                use _nexus_logic_bus(_eng, 3, __("ШИНА D"), 34, 406, _b3[3], True)

                                use _nexus_logic_socket_2pin(_eng, "S1", 382, 44, _eng.slots["S1"], _n3["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 382, 206, _eng.slots["S2"], _n3["S2"])
                                use _nexus_logic_socket_2pin(_eng, "S3", 382, 368, _eng.slots["S3"], _n3["S3"])
                                use _nexus_logic_inv_bay(_eng, "INV1", 756, 59, _eng.invs["INV1"], _n3["INV1"])
                                use _nexus_logic_inv_bay(_eng, "INV2", 756, 180, _eng.invs["INV2"], _n3["INV2"])

                                use _nexus_logic_kz_node(974, 418, _view["kz"])
                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 52, _view["gates"]["G1"], True, _pa["gates"]["G1"], _pb["gates"]["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 173, _view["gates"]["G2"], True, _pa["gates"]["G2"], _pb["gates"]["G2"])
                                use _nexus_logic_output_gate(__("ЗАТВОР III"), 1188, 290, _view["gates"]["G3"], True, _pa["gates"]["G3"], _pb["gates"]["G3"])
                                use _nexus_logic_kz_guard(1188, 406, _view["kz"], True, _pa["kz"], _pb["kz"])

                    # --- 4. Нижняя панель: Лоток DIP-чипов | Кнопка справочника | Кнопка «ЗАМКНУТЬ» ---
                    hbox:
                        xysize (1480, 144)
                        spacing 16

                        # Лоток микрочипов
                        frame:
                            background Solid("#091122ee")
                            padding (12, 10)
                            xysize (858, 144)

                            hbox:
                                spacing 10
                                yalign 0.5
                                xalign 0.5

                                for _chip in _eng.get_tray_chips():
                                    $ _cm = LOGIC_GATE_META[_chip]
                                    $ _cloc = _eng.find_chip_location(_chip)
                                    $ _csel = (_eng.selected_chip == _chip)
                                    $ _cb = "#ffffff" if _csel else (_cm["color"] if _cloc is None else "#3d5170")
                                    $ _cbg = _cm["bg_sel"] if _csel else (_cm["bg"] if _cloc is None else "#0c1424aa")

                                    button:
                                        xysize (158, 118)
                                        padding (0, 0)
                                        background Solid(_cb)
                                        hover_background Solid("#ffffffdd")
                                        action Function(_eng.select_tray_chip, _chip)

                                        frame:
                                            background Solid(_cbg)
                                            margin (2, 2)
                                            padding (8, 6)
                                            xfill True
                                            yfill True

                                            vbox:
                                                xfill True
                                                yfill True
                                                spacing 2

                                                hbox:
                                                    xfill True
                                                    text _chip font UI_FONT_BOLD size 16 color (_cm["color"] if _cloc is None else "#7388a8") substitute False
                                                    text _cm["key"] font UI_FONT_BOLD size 12 color NEXUS_TEXT_MUTED xalign 1.0 yalign 0.5 substitute False

                                                add Transform(_cm["icon"], xysize=(76, 42), matrixcolor=TintMatrix(_cm["color"] if _cloc is None else "#536888")) xalign 0.5

                                                if _cloc is not None:
                                                    text (__("В {}").format(_cloc)) font UI_FONT_BOLD size 12 color NEXUS_ACCENT_CYAN xalign 0.5 substitute False
                                                else:
                                                    text _cm["formula"] font UI_FONT_SEMIBOLD size 12 color NEXUS_TEXT_SECONDARY xalign 0.5 substitute False

                        # Статичная кнопка-карточка открытия отдельного окна «Справочник вентилей»
                        use _nexus_logic_guide_launcher(_eng, 362)

                        # Главная кнопка «ЗАМКНУТЬ КАСКАД»
                        $ _ready = _ev["all_ok"]
                        $ _kz_warn = _ev["kz_any"]
                        $ _sub_border = "#7ce8a8ff" if _ready else ("#ff5a4eff" if _kz_warn else NEXUS_ACCENT_GOLD)
                        $ _sub_bg = "#14402ef5" if _ready else ("#3d1418f2" if _kz_warn else "#2f2712f0")
                        $ _sub_hov = "#1c5a40ff" if _ready else ("#571c22ff" if _kz_warn else "#4a3c1bff")

                        button:
                            xsize 228
                            yfill True
                            padding (0, 0)
                            background Solid(_sub_border)
                            hover_background Solid("#ffffff")
                            action Function(_eng.submit_cascade)

                            frame:
                                background Solid(_sub_bg)
                                margin (2, 2)
                                padding (12, 10)
                                xfill True
                                yfill True

                                vbox:
                                    align (0.5, 0.5)
                                    spacing 6
                                    text __("ЗАМКНУТЬ\nКАСКАД") font UI_FONT_BOLD size 20 color ("#d8ffea" if _ready else ("#ffb2aa" if _kz_warn else "#ffebaa")) xalign 0.5 text_align 0.5 substitute False
                                    text (__("ГОТОВО [SPACE]") if _ready else (__("УГРОЗА КЗ! (-5с)") if _kz_warn else __("ПРОВЕРИТЬ [SPACE]"))) font UI_FONT_BOLD size 12 color (_sub_border) xalign 0.5 substitute False
