################################################################################
## Глава 5 · Робототехника (Стенд №4) — Ремастер калибровки гидравлики (314 PSI)
## Semitone Resonance — Hold-and-Balance физика в реальном времени, 60 FPS GPU
## манометр (GLSL 300), живая камера ампулы «Цито-В» без самолечения трещин
## и модульный экран Game Over при раздавливании стекла.
################################################################################

init -5 python:
    import math as _hy_math
    import random as _hy_rng
    import time as _hy_time
    import pygame as _hy_pygame

    # ==========================================================================
    # GLSL 300 GPU-шейдер круглого аналогового манометра 0..600 PSI (270° дуга)
    # Строго premultiplied alpha (rgb = col * alpha), без pow(<=0)
    # ==========================================================================
    renpy.register_shader("custom.nexus_hydraulic_gauge",
        glsl=300,
        variables="""
            uniform float u_psi;
            uniform float u_target_psi;
            uniform float u_target_tol;
            uniform float u_danger_low;
            uniform float u_danger_high;
            uniform float u_hold_ratio;
            uniform float u_in_zone;
            uniform float u_danger;
            uniform float u_grace;
            uniform float u_shock_warn;
            uniform float u_shock_dir;
            uniform float u_damper_on;
            uniform float u_time;
            uniform float u_no_flash;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 p = (v_tex_coord - vec2(0.5, 0.5)) * 2.0;
            float r = sqrt(dot(p, p) + 0.000001);
            float ang = 0.0;
            if (r > 0.0005) {
                ang = degrees(atan(p.x, -p.y)); // -180..+180, 0 = 12 часов
            }

            float aa = 0.0075;
            float R_outer = 0.92;
            float R_bezel = 0.84;
            float R_face  = 0.81;

            // 1. Внешняя мягкая тень + стальной скошенный корпус манометра
            float sh_d = max(0.0, r - R_outer);
            float shadow_a = exp(-(sh_d * sh_d) * 55.0) * 0.62;
            if (shadow_a < 0.004) { shadow_a = 0.0; }

            float outer_m = clamp((R_outer - r) / aa + 0.5, 0.0, 1.0);
            float bezel_in = clamp((R_bezel - r) / aa + 0.5, 0.0, 1.0);
            float face_m = clamp((R_face - r) / aa + 0.5, 0.0, 1.0);

            // Металлический ободок с тонким верхним бликом
            float rim_hi = clamp(0.5 - p.y * 0.55, 0.0, 1.0);
            vec3 bezel_col = mix(vec3(0.14, 0.21, 0.33), vec3(0.42, 0.56, 0.74), rim_hi);
            float rim_edge = clamp((0.012 - abs(r - R_outer + 0.008)) / aa + 0.5, 0.0, 1.0);
            bezel_col = mix(bezel_col, vec3(0.62, 0.78, 0.96), rim_edge * 0.65);

            // Тёмный дымчато-стальной циферблат
            vec3 face_col = mix(vec3(0.055, 0.088, 0.148), vec3(0.025, 0.042, 0.078), clamp(r / R_face, 0.0, 1.0));
            // Лёгкая диагональная сетка на циферблате
            float rad_ring = clamp((0.004 - abs(r - 0.54)) / aa + 0.5, 0.0, 1.0);
            face_col = mix(face_col, vec3(0.16, 0.28, 0.44), rad_ring * 0.35);

            vec3 col = mix(vec3(0.01, 0.02, 0.04), bezel_col, outer_m);
            col = mix(col, vec3(0.02, 0.04, 0.08), bezel_in);
            col = mix(col, face_col, face_m);
            float alpha = max(shadow_a, outer_m);

            // 2. Дуга шкалы 0..600 PSI (-135° .. +135°)
            float in_arc = step(-135.5, ang) * step(ang, 135.5);
            float psi_at_ang = ((ang + 135.0) / 270.0) * 600.0;

            if (in_arc > 0.5) {
                // Динамическая внешняя дуга опасных и безопасного коридора (r = 0.743..0.787)
                float zone_r = clamp((0.022 - abs(r - 0.765)) / aa + 0.5, 0.0, 1.0);
                vec3 zcol = vec3(0.32, 0.64, 0.90);
                float is_red = step(psi_at_ang, u_danger_low) + step(u_danger_high, psi_at_ang);
                if (is_red > 0.5) {
                    vec3 red_armed = (psi_at_ang < u_danger_low) ? vec3(0.96, 0.28, 0.34) : vec3(1.0, 0.20, 0.18);
                    vec3 red_grace = vec3(0.76, 0.44, 0.26);
                    zcol = mix(red_armed, red_grace, clamp(u_grace, 0.0, 1.0));
                }
                col = mix(col, zcol, zone_r * 0.88);

                // Чёткие алые засечки на движущихся границах красной зоны
                float d_lo_ang = -135.0 + (u_danger_low / 600.0) * 270.0;
                float d_hi_ang = -135.0 + (u_danger_high / 600.0) * 270.0;
                float wall_d = min(abs(ang - d_lo_ang), abs(ang - d_hi_ang));
                float wall_m = clamp((1.15 - wall_d) / 0.45 + 0.5, 0.0, 1.0) * clamp((0.085 - abs(r - 0.715)) / aa + 0.5, 0.0, 1.0);
                vec3 wall_c = mix(vec3(1.0, 0.32, 0.28), vec3(1.0, 0.78, 0.36), clamp(u_grace, 0.0, 1.0));
                col = mix(col, wall_c, wall_m * 0.96);

                // Светящийся клин активного целевого окна (Target ± Tol)
                float t_dist = abs(psi_at_ang - u_target_psi);
                if (t_dist <= u_target_tol + 2.0) {
                    float t_ang_m = clamp((u_target_tol - t_dist) / 1.8 + 0.5, 0.0, 1.0);
                    float t_rad_m = step(0.41, r) * clamp((0.77 - r) / aa + 0.5, 0.0, 1.0);
                    float t_band = clamp((0.028 - abs(r - 0.74)) / aa + 0.5, 0.0, 1.0);
                    vec3 tcol = mix(vec3(1.0, 0.84, 0.36), vec3(0.38, 0.96, 0.64), u_in_zone);
                    float wedge_a = t_ang_m * t_rad_m * (0.20 + 0.14 * u_in_zone);
                    col = clamp(col + tcol * wedge_a, 0.0, 1.0);
                    col = mix(col, tcol, t_ang_m * t_band * 0.92);
                }

                // Эталонная золотая засечка 314 PSI (Pi)
                float pi_ang = -135.0 + (314.0 / 600.0) * 270.0;
                float pi_d = abs(ang - pi_ang);
                float pi_m = clamp((0.85 - pi_d) / 0.45 + 0.5, 0.0, 1.0) * clamp((0.068 - abs(r - 0.725)) / aa + 0.5, 0.0, 1.0);
                col = mix(col, vec3(1.0, 0.90, 0.48), pi_m * 0.95);

                // Мелкие риски каждые 10 PSI (4.5°) и крупные каждые 50 PSI (22.5°)
                float a_shift = ang + 135.0;
                float mod10 = abs(mod(a_shift + 2.25, 4.5) - 2.25);
                float mod50 = abs(mod(a_shift + 11.25, 22.5) - 11.25);

                float tk10 = clamp((0.55 - mod10) / 0.35 + 0.5, 0.0, 1.0) * clamp((0.026 - abs(r - 0.715)) / aa + 0.5, 0.0, 1.0);
                float tk50 = clamp((0.95 - mod50) / 0.40 + 0.5, 0.0, 1.0) * clamp((0.048 - abs(r - 0.700)) / aa + 0.5, 0.0, 1.0);
                col = mix(col, vec3(0.76, 0.86, 0.98), tk10 * 0.52);
                col = mix(col, vec3(0.95, 0.98, 1.0), tk50 * 0.92);

                // Внутреннее круговое кольцо прогресса удержания (r = 0.34)
                float prog_r = clamp((0.022 - abs(r - 0.34)) / aa + 0.5, 0.0, 1.0);
                col = mix(col, vec3(0.11, 0.18, 0.29), prog_r * 0.85);
                float prog_ang = -135.0 + clamp(u_hold_ratio, 0.0, 1.0) * 270.0;
                if (ang <= prog_ang && u_hold_ratio > 0.005) {
                    float p_edge = clamp((prog_ang - ang) / 2.2, 0.0, 1.0);
                    vec3 pcol = mix(vec3(0.32, 0.94, 0.66), vec3(0.86, 1.0, 0.66), u_hold_ratio);
                    float pglow = exp(-((r - 0.34) * (r - 0.34)) * 900.0) * 0.55 * p_edge;
                    col = clamp(col + pcol * pglow, 0.0, 1.0);
                    col = mix(col, pcol, prog_r * p_edge);
                }
            }

            // 3. Тревожное свечение циферблата при опасном давлении или гидроударе
            if (u_danger > 0.01) {
                float pulse = (u_no_flash > 0.5) ? 0.65 : (0.55 + 0.45 * sin(u_time * 10.0));
                float d_ring = clamp((0.045 - abs(r - R_face + 0.02)) / aa + 0.5, 0.0, 1.0);
                col = clamp(col + vec3(1.0, 0.22, 0.18) * (d_ring * u_danger * pulse * 0.72), 0.0, 1.0);
            }
            if (u_shock_warn > 0.01) {
                float spulse = (u_no_flash > 0.5) ? 0.72 : (0.50 + 0.50 * sin(u_time * 22.0));
                float side_ok = (u_shock_dir >= 0.0) ? step(0.0, p.x) : step(p.x, 0.0);
                float s_ring = clamp((0.040 - abs(r - 0.54)) / aa + 0.5, 0.0, 1.0);
                vec3 s_col = (u_shock_dir >= 0.0) ? vec3(1.0, 0.46, 0.16) : vec3(1.0, 0.72, 0.20);
                col = clamp(col + s_col * (s_ring * u_shock_warn * spulse * (0.35 + 0.65 * side_ok)), 0.0, 1.0);
            }
            if (u_damper_on > 0.01) {
                float dm_ring = clamp((0.018 - abs(r - 0.40)) / aa + 0.5, 0.0, 1.0);
                col = clamp(col + vec3(0.76, 0.54, 1.0) * (dm_ring * u_damper_on * 0.65), 0.0, 1.0);
            }

            // 4. Физическая взвешенная стрелка манометра
            float n_deg = -135.0 + clamp(u_psi / 600.0, 0.0, 1.0) * 270.0;
            float n_rad = radians(n_deg);
            vec2 ndir = vec2(sin(n_rad), -cos(n_rad));
            vec2 nperp = vec2(-ndir.y, ndir.x);

            float proj = dot(p, ndir);
            float perp_d = abs(dot(p, nperp));

            // Конусная форма иглы от -0.16 до +0.74
            float in_len = step(-0.16, proj) * step(proj, 0.74);
            float t_tip = clamp((proj + 0.16) / 0.90, 0.0, 1.0);
            float half_w = mix(0.028, 0.007, t_tip);
            float n_core = clamp((half_w - perp_d) / aa + 0.5, 0.0, 1.0) * in_len;
            float n_hot  = clamp((half_w * 0.42 - perp_d) / aa + 0.5, 0.0, 1.0) * in_len;

            // Мягкое свечение вдоль стрелки
            float proj_c = clamp(proj, -0.14, 0.74);
            float seg_d = length(p - ndir * proj_c);
            float n_glow = exp(-(seg_d * seg_d) * 420.0) * 0.52;
            vec3 ncol = mix(vec3(1.0, 0.28, 0.22), vec3(0.42, 1.0, 0.72), u_in_zone * 0.35);
            col = clamp(col + ncol * n_glow * face_m, 0.0, 1.0);
            col = mix(col, ncol, n_core);
            col = mix(col, vec3(1.0, 0.95, 0.92), n_hot);

            // Центральный стальной колпачок оси
            float hub_m = clamp((0.088 - r) / aa + 0.5, 0.0, 1.0);
            float hub_in = clamp((0.056 - r) / aa + 0.5, 0.0, 1.0);
            vec3 hub_c = mix(vec3(0.28, 0.38, 0.52), vec3(0.84, 0.90, 0.98), clamp(0.6 - p.y * 5.0, 0.0, 1.0));
            col = mix(col, hub_c, hub_m);
            col = mix(col, vec3(0.55, 0.66, 0.80), hub_in * 0.45);

            // Тонкий верхний стеклянный блик на циферблате
            float glass_d = length(p - vec2(-0.22, -0.42));
            float glass_hi = exp(-(glass_d * glass_d) * 3.8) * 0.09 * face_m;
            col = clamp(col + vec3(0.85, 0.95, 1.0) * glass_hi, 0.0, 1.0);

            alpha = clamp(alpha, 0.0, 1.0);
            fragment_color = vec4(clamp(col, 0.0, 1.0) * alpha, alpha);
        """
    )


init -2 python:
    # ==========================================================================
    # ЕДИНЫЙ КОНФИГ БАЛАНСА ГИДРАВЛИКИ (Стенд №4 · Ампула «Цито-В»)
    # Все числа физики, этапов, урона, демпфера и срывов читаются напрямую отсюда.
    # ==========================================================================
    HYD_BALANCE = {
        # --- 1. Шкала давления (PSI) и стартовое состояние ---
        "min_psi":                0.0,            # Нижний физический упор шкалы
        "max_psi":                600.0,          # Верхний физический упор шкалы
        "pi_psi":                 314.0,          # Эталонная цель (π)
        "init_danger_low":        110.0,          # Стартовая нижняя красная стена до сжатия
        "init_danger_high":       480.0,          # Стартовая верхняя красная стена до сжатия
        "stage1_target_range":    (368, 412),     # Случайная цель Этапа I (min, max PSI)
        "start_psi_offset_range": (36, 50),       # Насколько выше цели Этапа I стартует стрелка (PSI)
        "start_psi_max":          462.0,          # Потолок стартового давления (PSI)
        "wall_bounce_factor":     0.25,           # Отскок скорости от крайних упоров 0 / 600 PSI

        # --- 2. Клапаны (W / S), инерция и предел скорости ---
        "pump_accel":             290.0,          # Нагнетание W / UP (+PSI/с²)
        "vent_accel":             -305.0,         # Стравливание S / DOWN (-PSI/с²)
        "base_drag":              1.35,           # Базовое трение стрелки без демпфера
        "damper_drag":            10.50,          # Сила торможения при зажатом [SPACE]
        "max_vel":                380.0,          # Предельная скорость стрелки (PSI/с)

        # --- 3. Гидродемпфер [SPACE]: нагрев, остывание, блок и гашение ---
        "damper_heat_rate":       76.0,           # Нагрев при удержании (%/с, ~1.32с до 100%)
        "damper_cool_rate":       47.0,           # Остывание при отпускании (%/с)
        "damper_overheat_lock":   2.30,           # Длительность блокировки при перегреве 100% (сек)
        "damper_cooldown":        0.85,           # Анти-спам КД после отпускания [SPACE] (сек)
        "damper_wave_mult":       0.22,           # Доля волн насоса при зажатом [SPACE] (0.22 = гасит 78%)
        "damper_slam_pass":       0.18,           # Доля импульса крупного гидроудара при [SPACE] (0.18 = гасит 82%)
        "damper_damage_mult":     0.45,           # Множитель урона стеклу при активном [SPACE] (0.45 = блок 55%)

        # --- 4. Процедурный дрейф и пульсация насоса ---
        "leak_accel_range":       (28.0, 44.0),       # Сила дрейфа магистрали (PSI/с²)
        "leak_dir_pool":          (-1.0, -1.0, 1.0),  # Веса направления дрейфа (2/3 вниз, 1/3 вверх)
        "wave_freq_range":        (0.95, 1.48),       # Базовая частота пульсации насоса (Гц)
        "wave_amp_range":         (72.0, 102.0),      # Базовая амплитуда волны насоса (PSI/с²)
        "stage1_wave_amp":        42.0,               # Амплитуда волны на Этапе I (PSI/с²)
        "stage1_wave_freq_mult":  4.8,                # Угловой множитель частоты волны на Этапе I
        "stage3_harmonic2_amp":   0.45,               # Вес второй гармоники на Этапе III
        "stage3_harmonic2_freq":  11.8,               # Угловой множитель 2-й гармоники на Этапе III
        "stage3_wave_mult":       1.22,               # Общий множитель волн на Этапе III

        # --- 5. Урон стеклу ампулы «Цито-В» и пороги трещин ---
        "red_damage_base":        60.0,           # Базовый урон в красной зоне (%/с)
        "red_damage_per_psi":     1.40,           # Доп. урон за каждый 1 PSI вглубь красной зоны (%/с)
        "red_soft_window":        1.0,            # Длительность мягкого окна входа в красную зону (сек)
        "red_soft_mult":          0.25,           # Множитель урона внутри мягкого окна входа
        "red_exposure_cool_rate": 1.50,           # Скорость сброса мягкого окна в безопасной зоне (сек/с)
        "crack_thresholds":       (80.0, 55.0, 30.0),  # Пороги целостности (%) для стадий трещин 1 / 2 / 3

        # --- 6. Откат прогресса стабилизации и интервалы срывов ---
        "hold_decay_safe":        0.25,           # Откат прогресса вне цели в безопасном буфере (сек/с)
        "hold_decay_danger":      1.00,           # Откат прогресса в красной зоне (сек/с)
        "dir_flip_chance":        0.65,           # Вероятность смены стороны ↑/↓ следующего рывка/удара
        "jolt_post_warn_delay":   0.55,           # Мин. задержка микро-рывка при старте телеграфа удара (сек)
        "jolt_post_slam_delay":   0.85,           # Пауза для микро-рывков сразу после крупного удара (сек)

        # --- 7. Индивидуальные параметры этапов I / II / III ---
        "stages": {
            1: {
                "target":              None,           # None = процедурный stage1_target
                "tolerance":           20.0,           # Полуширина целевого окна (±PSI)
                "hold_time":           8.0,            # Время удержания этапа (сек)
                "danger_buffer":       18.0,           # Отступ от края цели до красной стены (+PSI)
                "grace_time":          1.20,           # Безопасное время сжатия стен на старте (сек)
                "leak_mult":           2.0,           # Множитель дрейфа на этапе
                "shock_first_cd":      (1.8, 2.4),     # Пауза до первого крупного гидроудара (сек)
                "shock_cd":            (2.6, 3.4),     # Пауза между гидроударами (сек)
                "shock_warn_time":     0.65,           # Длительность телеграфа ↑/↓ перед ударом (сек)
                "shock_impulse":       210.0,          # Импульс гидроудара без демпфера (PSI/с)
                "jolt_cd":             (1.65, 2.15),   # Интервал внезапных микро-рывков (сек)
                "jolt_impulse":        (85.0, 110.0),  # Сила микро-рывка без демпфера (PSI/с)
                "jolt_damper_pass":    0.28,           # Доля микро-рывка при зажатом [SPACE]
            },
            2: {
                "target":              314.0,
                "tolerance":           15.0,
                "hold_time":           7.0,
                "danger_buffer":       17.0,
                "grace_time":          1.20,
                "leak_mult":           1.00,
                "shock_first_cd":      (1.4, 2.0),
                "shock_cd":            (2.1, 2.9),
                "shock_warn_time":     0.33,
                "shock_impulse":       245.0,
                "jolt_cd":             (1.35, 1.85),
                "jolt_impulse":        (35.0, 50.0),
                "jolt_damper_pass":    0.25,
            },
            3: {
                "target":              314.0,
                "tolerance":           7.5,
                "hold_time":           10.0,
                "danger_buffer":       15.0,
                "grace_time":          0.25,
                "leak_mult":           1.20,
                "shock_first_cd":      (1.2, 1.7),
                "shock_cd":            (1.2, 1.7),
                "shock_warn_time":     0.25,
                "shock_impulse":       135.0,
                "jolt_cd":             (0.25, 0.75),
                "jolt_impulse":        (10.0, 20.0),
                "jolt_damper_pass":    0.22,
            },
        },
    }

    _ch5_hydraulic_engine = None

    class NexusHydraulicEngine(renpy.store.object):
        """
        60 FPS хардкорный физический симулятор гидравлического калибратора Стенда №4.
        """

        def __init__(self):
            self.reset()

        def _cfg(self):
            return HYD_BALANCE

        def _stage_cfg(self, stage=None):
            st = self.stage if stage is None else int(stage)
            stages = HYD_BALANCE["stages"]
            return stages.get(st, stages[3])

        def reset(self):
            cfg = self._cfg()
            s1_lo, s1_hi = cfg["stage1_target_range"]
            off_lo, off_hi = cfg["start_psi_offset_range"]
            self.stage1_target = float(_hy_rng.randint(int(s1_lo), int(s1_hi)))
            self.start_psi = float(min(cfg["start_psi_max"], self.stage1_target + _hy_rng.randint(int(off_lo), int(off_hi))))

            # Процедурная утечка или подсос на Этапах 1–3
            leak_sign = float(_hy_rng.choice(cfg["leak_dir_pool"]))
            lk_lo, lk_hi = cfg["leak_accel_range"]
            wf_lo, wf_hi = cfg["wave_freq_range"]
            wa_lo, wa_hi = cfg["wave_amp_range"]
            self.leak_accel = leak_sign * float(_hy_rng.uniform(lk_lo, lk_hi))
            self.wave_freq = float(_hy_rng.uniform(wf_lo, wf_hi))
            self.wave_amp = float(_hy_rng.uniform(wa_lo, wa_hi))
            self.wave_phase = float(_hy_rng.uniform(0.0, 6.283))

            # Основное физическое состояние
            self.psi = self.start_psi
            self.vel = 0.0
            self.engaged = False      # Физика и урон стоят на паузе до первого нажатия!
            self.stage = 1            # 1 | 2 | 3
            self.hold_time = 0.0
            self.sim_time = 0.0

            # Динамические смыкающиеся красные стены и безопасный переход между этапами
            self.danger_low = float(cfg["init_danger_low"])
            self.danger_high = float(cfg["init_danger_high"])
            self._wall_from_lo = self.danger_low
            self._wall_from_hi = self.danger_high
            self.grace_timer = 0.0
            self.grace_duration = float(self._stage_cfg(1)["grace_time"])

            # Целостность стекла ампулы «Цито-В» (100% -> 0%, без самолечения!)
            self.integrity = 100.0
            self.red_exposure = 0.0
            self._creak_cd = 0.0
            self._valve_sfx_cd = 0.0

            # Гидродемпфер [SPACE] с нагревом, блокировкой при перегреве и анти-спам КД
            self.damper_heat = 0.0
            self.damper_overheated = False
            self.damper_lock_timer = 0.0
            self.damper_cd_timer = 0.0
            self._damper_was_on = False

            # Повторяющиеся телеграфируемые гидроудары + внезапные микро-рывки на всех 3 этапах
            self.shock_dir = float(_hy_rng.choice([-1.0, 1.0]))
            self.shock_state = "cooldown"   # "cooldown" | "warn"
            self.shock_timer = self._schedule_next_shock(first_on_stage=True)
            self.micro_jolt_dir = float(_hy_rng.choice([-1.0, 1.0]))
            self.micro_jolt_timer = self._schedule_next_jolt()

            # Состояние вводов (клавиатура + удержание ЛКМ + геймпад)
            self.key_hold = {"pump": False, "vent": False, "damper": False}
            self.mouse_hold = {"pump": False, "vent": False, "damper": False}

            # Финальные фазы
            self.phase = "active"       # "active" | "releasing" | "shattered"
            self.phase_timer = 0.0
            self.jaw_open = 0.0         # 0.0 = зажато, 1.0 = разжато при победе
            self.shake_nonce = 0

            self.banner_title = __("ЭТАП I · СБРОС СТОПОРА (ОЖИДАНИЕ КАСАНИЯ)")
            self.banner_sub = __("Удерживайте СТРАВЛИВАНИЕ (S / DOWN). Красные стены сожмутся вокруг цели — гасите рывки через SPACE!")
            self.banner_tone = "info"

            self._last_perf_t = _hy_time.perf_counter()
            self._sync_store()

        def stage_spec(self, stage=None):
            sc = self._stage_cfg(stage)
            tgt = self.stage1_target if sc["target"] is None else float(sc["target"])
            return (tgt, float(sc["tolerance"]), float(sc["hold_time"]))

        def stage_danger_bounds(self, stage=None):
            cfg = self._cfg()
            sc = self._stage_cfg(stage)
            tgt, tol, _ = self.stage_spec(stage)
            buf = float(sc["danger_buffer"])
            return (max(cfg["min_psi"], tgt - tol - buf), min(cfg["max_psi"], tgt + tol + buf))

        def _pick_dir(self, prev_dir):
            if _hy_rng.random() < float(self._cfg()["dir_flip_chance"]):
                return -float(prev_dir)
            return float(prev_dir)

        def _schedule_next_jolt(self):
            lo, hi = self._stage_cfg()["jolt_cd"]
            return float(_hy_rng.uniform(lo, hi))

        def _schedule_next_shock(self, first_on_stage=False):
            sc = self._stage_cfg()
            lo, hi = sc["shock_first_cd"] if first_on_stage else sc["shock_cd"]
            return float(_hy_rng.uniform(lo, hi))

        def _shock_spec(self):
            sc = self._stage_cfg()
            return (float(sc["shock_warn_time"]), float(sc["shock_impulse"]))

        def _begin_stage_grace(self, duration=None):
            if duration is None:
                duration = float(self._stage_cfg()["grace_time"])
            self.grace_duration = max(0.05, float(duration))
            self.grace_timer = self.grace_duration
            self.red_exposure = 0.0
            self._wall_from_lo = float(self.danger_low)
            self._wall_from_hi = float(self.danger_high)
            self.shock_state = "cooldown"
            self.shock_timer = self._schedule_next_shock(first_on_stage=True)
            self.micro_jolt_timer = self._schedule_next_jolt()

        def is_holding(self, role):
            return bool(self.key_hold.get(role, False) or self.mouse_hold.get(role, False))

        def is_damper_active(self):
            return (
                self.is_holding("damper")
                and (not self.damper_overheated)
                and (self.damper_cd_timer <= 0.0)
                and self.phase == "active"
            )

        def set_mouse_hold(self, role, active):
            if role in self.mouse_hold:
                self.mouse_hold[role] = bool(active)
                if active and not self.engaged and self.phase == "active":
                    self._engage_rig()

        def release_all_holds(self):
            for k in self.key_hold:
                self.key_hold[k] = False
            for k in self.mouse_hold:
                self.mouse_hold[k] = False

        def _engage_rig(self):
            self.engaged = True
            self._begin_stage_grace()
            self.banner_title = __("ЭТАП I · СБРОС СТОПОРА — УДЕРЖИВАЙТЕ {:.0f} PSI").format(self.stage1_target)
            self.banner_sub = __("Красные стены смыкаются вплотную к цели! Гасите резкие скачки и сбросы короткими нажатиями SPACE.")
            self.banner_tone = "info"

        def _sync_store(self):
            # Поддерживаем обратную совместимость телеметрии для F9 инспектора
            store.ch5_hydraulic_stage = self.stage
            store.ch5_hydraulic_psi = round(self.psi, 1)
            store.ch5_hydraulic_integrity = int(round(self.integrity))
            store.ch5_hydraulic_heat = int(round(self.damper_heat))
            store.ch5_clock_hours = int(self.psi // 100)
            store.ch5_clock_minutes = int(self.psi % 100)

        def get_crack_stage(self):
            c1, c2, c3 = self._cfg()["crack_thresholds"]
            if self.integrity <= 0.0:
                return 4
            if self.integrity < c3:
                return 3
            if self.integrity < c2:
                return 2
            if self.integrity < c1:
                return 1
            return 0

        def get_hold_ratio(self):
            _, _, req = self.stage_spec()
            return max(0.0, min(1.0, self.hold_time / max(0.1, req)))

        def is_in_target(self):
            tgt, tol, _ = self.stage_spec()
            return abs(self.psi - tgt) <= tol

        def is_in_danger(self):
            if self.grace_timer > 0.0:
                return False
            return (self.psi > self.danger_high) or (self.psi < self.danger_low)

        def is_ready_to_finish(self):
            return self.phase in ("releasing", "shattered") and self.phase_timer <= 0.0

        def _trigger_shatter(self):
            if self.phase == "shattered":
                return
            self.integrity = 0.0
            self.phase = "shattered"
            self.phase_timer = 0.72
            self.release_all_holds()
            if not getattr(persistent, "reduce_screen_shake", False):
                self.shake_nonce += 1
            nexus_play_sfx("hyd_glass_shatter", volume=1.0, channel="sound")
            self.banner_title = __("КРИТИЧЕСКИЙ ПЕРЕГРУЗ! АМПУЛА «ЦИТО-В» РАЗДАВЛЕНА!")
            self.banner_sub = __("Стекло не выдержало давления стальных клешней манипулятора...")
            self.banner_tone = "err"
            self._sync_store()

        def _trigger_release(self):
            if self.phase == "releasing":
                return
            self.phase = "releasing"
            self.phase_timer = 0.95
            self.hold_time = self.stage_spec(3)[2]
            self.release_all_holds()
            nexus_play_sfx("hyd_clamp_release", volume=1.0, channel="sound")
            self.banner_title = __("314 PSI (π) ЗАФИКСИРОВАНО! СТРАВЛИВАНИЕ ЗАЖИМА...")
            self.banner_sub = __("Давление падает в ноль — стальные захваты отпускают ампулу «Цито-В»!")
            self.banner_tone = "ok"
            self._sync_store()

        def _poll_keyboard_sync(self):
            """Надёжная синхронизация удержанных клавиш (исключает залипание при потере фокуса)."""
            try:
                keys = _hy_pygame.key.get_pressed()
                if keys:
                    p = bool(keys[_hy_pygame.K_w] or keys[_hy_pygame.K_UP] or keys[_hy_pygame.K_d] or keys[_hy_pygame.K_RIGHT])
                    v = bool(keys[_hy_pygame.K_s] or keys[_hy_pygame.K_DOWN] or keys[_hy_pygame.K_a] or keys[_hy_pygame.K_LEFT])
                    dm = bool(keys[_hy_pygame.K_SPACE])
                    self.key_hold["pump"] = p
                    self.key_hold["vent"] = v
                    self.key_hold["damper"] = dm
                    if (p or v or dm) and not self.engaged and self.phase == "active":
                        self._engage_rig()
            except Exception:
                pass

        def tick(self):
            now = _hy_time.perf_counter()
            if (
                renpy.get_screen("dev_minigame_launcher")
                or renpy.get_screen("minigame_gameover_screen")
                or renpy.get_screen("minigame_skip_confirm")
                or renpy.get_screen("confirm")
                or renpy.get_screen("_preferences")
                or renpy.get_screen("_accessibility")
            ):
                self._last_perf_t = now
                self.release_all_holds()
                return

            dt = min(0.04, max(0.0, now - self._last_perf_t))
            self._last_perf_t = now

            if self.phase == "releasing":
                self.phase_timer = max(0.0, self.phase_timer - dt)
                # Эффектное стравливание стрелки к 0 PSI и раскрытие клешней!
                self.psi = max(0.0, self.psi - 420.0 * dt)
                self.jaw_open = min(1.0, self.jaw_open + 1.45 * dt)
                self._sync_store()
                return

            if self.phase == "shattered":
                self.phase_timer = max(0.0, self.phase_timer - dt)
                self._sync_store()
                return

            self._poll_keyboard_sync()

            if not self.engaged:
                self._sync_store()
                return

            cfg = self._cfg()
            sc = self._stage_cfg()

            self.sim_time += dt
            self._creak_cd = max(0.0, self._creak_cd - dt)
            self._valve_sfx_cd = max(0.0, self._valve_sfx_cd - dt)

            # 0. Плавное смыкание динамических красных стен на старте / смене этапа
            t_lo, t_hi = self.stage_danger_bounds()
            if self.grace_timer > 0.0:
                self.grace_timer = max(0.0, self.grace_timer - dt)
                p_t = 1.0 - (self.grace_timer / max(0.05, self.grace_duration))
                s_t = p_t * p_t * (3.0 - 2.0 * p_t)
                self.danger_low = self._wall_from_lo + (t_lo - self._wall_from_lo) * s_t
                self.danger_high = self._wall_from_hi + (t_hi - self._wall_from_hi) * s_t
            else:
                self.danger_low = t_lo
                self.danger_high = t_hi

            # 1. Нагрев / охлаждение / анти-спам КД гидродемпфера [SPACE] (из HYD_BALANCE)
            if self.damper_cd_timer > 0.0:
                self.damper_cd_timer = max(0.0, self.damper_cd_timer - dt)

            lock_dur = max(0.1, float(cfg["damper_overheat_lock"]))
            if self.damper_overheated:
                self.damper_lock_timer = max(0.0, self.damper_lock_timer - dt)
                self.damper_heat = max(0.0, self.damper_heat - (100.0 / lock_dur) * dt)
                if self.damper_lock_timer <= 0.0:
                    self.damper_overheated = False
                    self.damper_heat = 0.0

            damper_on = self.is_damper_active()
            if damper_on:
                if not self._damper_was_on:
                    nexus_play_sfx("hyd_damper_engage", volume=0.78, channel="ui_sfx")
                self.damper_heat = min(100.0, self.damper_heat + float(cfg["damper_heat_rate"]) * dt)
                if self.damper_heat >= 100.0:
                    self.damper_overheated = True
                    self.damper_lock_timer = lock_dur
                    self.damper_cd_timer = 0.0
                    damper_on = False
                    nexus_play_sfx("hyd_damper_overheat", volume=0.95, channel="ui_sfx")
                    self.banner_title = __("ПЕРЕГРЕВ ДЕМПФЕРА! БЛОКИРОВКА {:.1f} СЕК.!").format(lock_dur)
                    self.banner_sub = __("Демпфер отключён — удерживайте стрелку вручную на клапанах W/S!")
                    self.banner_tone = "err"
            else:
                if self._damper_was_on and not self.damper_overheated:
                    self.damper_cd_timer = max(0.0, float(cfg["damper_cooldown"]))
                if not self.damper_overheated:
                    self.damper_heat = max(0.0, self.damper_heat - float(cfg["damper_cool_rate"]) * dt)
            self._damper_was_on = damper_on

            # 2. Суммарное ускорение давления (клапаны + утечка + волна насоса)
            pump_on = self.is_holding("pump")
            vent_on = self.is_holding("vent")

            accel = 0.0
            if pump_on:
                accel += float(cfg["pump_accel"])
                if self._valve_sfx_cd <= 0.0:
                    nexus_play_sfx("hyd_valve_pump", volume=0.42, channel="ui_sfx1")
                    self._valve_sfx_cd = 0.20
            if vent_on:
                accel += float(cfg["vent_accel"])
                if self._valve_sfx_cd <= 0.0:
                    nexus_play_sfx("hyd_valve_vent", volume=0.45, channel="ui_sfx1")
                    self._valve_sfx_cd = 0.22

            wave_damp = float(cfg["damper_wave_mult"]) if damper_on else 1.0
            accel += self.leak_accel * float(sc["leak_mult"])
            if self.stage == 1:
                accel += _hy_math.sin(self.sim_time * self.wave_freq * float(cfg["stage1_wave_freq_mult"]) + self.wave_phase) * float(cfg["stage1_wave_amp"]) * wave_damp
            elif self.stage == 2:
                accel += _hy_math.sin(self.sim_time * self.wave_freq * 6.283 + self.wave_phase) * self.wave_amp * wave_damp
            else:
                w1 = _hy_math.sin(self.sim_time * self.wave_freq * 6.283 + self.wave_phase)
                w2 = float(cfg["stage3_harmonic2_amp"]) * _hy_math.sin(self.sim_time * self.wave_freq * float(cfg["stage3_harmonic2_freq"]) + 1.3)
                accel += (w1 + w2) * (self.wave_amp * float(cfg["stage3_wave_mult"])) * wave_damp

            # 3. Комбо: внезапные микро-рывки + повторяющиеся телеграфируемые гидроудары ↑/↓
            if self.grace_timer <= 0.0:
                warn_dur, slam_imp = self._shock_spec()

                if self.shock_state == "cooldown":
                    self.shock_timer -= dt
                    if self.shock_timer <= 0.0:
                        self.shock_dir = self._pick_dir(self.shock_dir)
                        self.shock_state = "warn"
                        self.shock_timer = warn_dur
                        self.micro_jolt_timer = max(self.micro_jolt_timer, float(cfg["jolt_post_warn_delay"]))
                        nexus_play_sfx("hyd_shock_warn", volume=0.95, channel="ui_sfx")
                        if self.shock_dir > 0.0:
                            self.banner_title = __("ВНИМАНИЕ: РЕЗКИЙ СКАЧОК ВВЕРХ (▲)! ЗАЖМИТЕ SPACE!")
                            self.banner_sub = __("Через полсекунды ударит напор вверх — погасите демпфером и сразу отпустите!")
                        else:
                            self.banner_title = __("ВНИМАНИЕ: РЕЗКИЙ СБРОС ВНИЗ (▼)! ЗАЖМИТЕ SPACE!")
                            self.banner_sub = __("Через полсекунды давление провалится вниз — поймайте удар демпфером!")
                        self.banner_tone = "err"
                elif self.shock_state == "warn":
                    self.shock_timer -= dt
                    if self.shock_timer <= 0.0:
                        self.shock_state = "cooldown"
                        self.shock_timer = self._schedule_next_shock(first_on_stage=False)
                        self.micro_jolt_timer = max(self.micro_jolt_timer, float(cfg["jolt_post_slam_delay"]))
                        if damper_on:
                            kick = self.shock_dir * slam_imp * float(cfg["damper_slam_pass"])
                            self.vel += kick
                            nexus_play_sfx("hyd_damper_engage", volume=0.95, channel="sound")
                            self.banner_title = __("ГИДРОУДАР ПОГАШЕН ДЕМПФЕРОМ! ОТПУСТИТЕ SPACE!")
                            self.banner_sub = __("Отличный тайминг — дайте демпферу остыть перед следующим сбросом!")
                            self.banner_tone = "ok"
                        else:
                            kick = self.shock_dir * slam_imp
                            self.vel += kick
                            if not getattr(persistent, "reduce_screen_shake", False):
                                self.shake_nonce += 1
                            nexus_play_sfx("hyd_damper_overheat", volume=0.95, channel="sound")
                            self.banner_title = __("ПРЯМОЙ ГИДРОУДАР! СТРЕЛКУ СОРВАЛО!")
                            self.banner_sub = __("Срочно гасите вылет демпфером [SPACE] и выводите стрелку из красной зоны!")
                            self.banner_tone = "err"

                # Внезапные резкие микро-рывки в случайную сторону (не накладываются на телеграф)
                if self.shock_state == "cooldown":
                    self.micro_jolt_timer -= dt
                    if self.micro_jolt_timer <= 0.0:
                        self.micro_jolt_dir = self._pick_dir(self.micro_jolt_dir)
                        self.micro_jolt_timer = self._schedule_next_jolt()
                        j_lo, j_hi = sc["jolt_impulse"]
                        j_imp = float(_hy_rng.uniform(j_lo, j_hi))
                        j_damp = float(sc["jolt_damper_pass"])
                        self.vel += self.micro_jolt_dir * j_imp * (j_damp if damper_on else 1.0)
                        nexus_play_sfx("hyd_valve_vent" if self.micro_jolt_dir < 0.0 else "hyd_valve_pump", volume=0.68, channel="ui_sfx1")

            # 4. Интеграция скорости и давления с вязким трением / демпфером
            drag = float(cfg["damper_drag"]) if damper_on else float(cfg["base_drag"])
            max_vel = float(cfg["max_vel"])
            bounce = float(cfg["wall_bounce_factor"])
            self.vel += accel * dt
            self.vel *= _hy_math.exp(-drag * dt)
            self.vel = max(-max_vel, min(max_vel, self.vel))
            self.psi += self.vel * dt

            if self.psi < cfg["min_psi"]:
                self.psi = float(cfg["min_psi"])
                self.vel = max(0.0, -self.vel * bounce)
            elif self.psi > cfg["max_psi"]:
                self.psi = float(cfg["max_psi"])
                self.vel = min(0.0, -self.vel * bounce)

            # 5. Урон стеклу ампулы «Цито-В» (мягкое окно входа + блок урона при активном SPACE)
            if self.grace_timer <= 0.0 and (self.psi > self.danger_high or self.psi < self.danger_low):
                in_soft_window = (self.red_exposure < float(cfg["red_soft_window"]))
                self.red_exposure += dt
                dmg_mult = float(cfg["red_soft_mult"]) if in_soft_window else 1.0
                if damper_on:
                    dmg_mult *= float(cfg["damper_damage_mult"])

                dmg_base = float(cfg["red_damage_base"])
                dmg_slope = float(cfg["red_damage_per_psi"])

                if self.psi > self.danger_high:
                    excess = self.psi - self.danger_high
                    drain = (dmg_base + dmg_slope * excess) * dmg_mult
                    self.integrity = max(0.0, self.integrity - drain * dt)
                    if self._creak_cd <= 0.0:
                        nexus_play_sfx("hyd_glass_creak", volume=0.95, channel="sound")
                        self._creak_cd = 0.34
                    if self.shock_state != "warn":
                        self.banner_title = __("ОПАСНЫЙ ПЕРЕЖИМ (>{:.0f} PSI)! СТЕКЛО ТРЕЩИТ!").format(self.danger_high)
                        self.banner_sub = __("Срочно стравливайте давление (S / DOWN) — ампула лопнет за секунду!")
                        self.banner_tone = "err"
                else:
                    deficit = self.danger_low - self.psi
                    drain = (dmg_base + dmg_slope * deficit) * dmg_mult
                    self.integrity = max(0.0, self.integrity - drain * dt)
                    if self._creak_cd <= 0.0:
                        nexus_play_sfx("hyd_glass_creak", volume=0.95, channel="sound")
                        self._creak_cd = 0.34
                    if self.shock_state != "warn":
                        self.banner_title = __("ПРОВАЛ ДАВЛЕНИЯ (<{:.0f} PSI)! СРЫВ КЛЕШНИ!").format(self.danger_low)
                        self.banner_sub = __("Срочно подкачайте давление (W / UP) — клешня роняет ампулу!")
                        self.banner_tone = "err"
            else:
                self.red_exposure = max(0.0, self.red_exposure - dt * float(cfg["red_exposure_cool_rate"]))

            if self.integrity <= 0.0:
                self._trigger_shatter()
                return

            # 6. Накопление удержания этапа и откат при выходе из цели / в красной зоне
            tgt, tol, req = self.stage_spec()
            if abs(self.psi - tgt) <= tol:
                self.hold_time = min(req, self.hold_time + dt)
                if self.hold_time >= req:
                    if self.stage < 3:
                        self.stage += 1
                        self.hold_time = 0.0
                        self._begin_stage_grace()
                        nexus_play_sfx("hyd_stage_lock", volume=0.95, channel="sound")
                        n_lo, n_hi = self.stage_danger_bounds(self.stage)
                        n_tgt, n_tol, _ = self.stage_spec(self.stage)
                        if self.stage == 2:
                            self.banner_title = __("ЭТАП II · СЖАТИЕ КОРИДОРА — УДЕРЖИТЕ {:.0f} PSI (π)").format(n_tgt)
                            self.banner_sub = __("Красные стены сходятся к {:.0f}–{:.0f} PSI! Держите {:.0f} ± {:.0f} PSI и ловите удары через SPACE.").format(n_lo, n_hi, n_tgt, n_tol)
                        else:
                            self.banner_title = __("ЭТАП III · ПРЕДЕЛЬНЫЙ РЕЖИМ {:.0f} PSI (π)!").format(n_tgt)
                            self.banner_sub = __("Коридор сжат до {:.0f}–{:.0f} PSI! Быстрые гидроудары — берегите демпфер!").format(n_lo, n_hi)
                        self.banner_tone = "ok"
                    else:
                        self._trigger_release()
                        return
            elif self.is_in_danger():
                self.hold_time = max(0.0, self.hold_time - dt * float(cfg["hold_decay_danger"]))
            else:
                self.hold_time = max(0.0, self.hold_time - dt * float(cfg["hold_decay_safe"]))

            self._sync_store()

        # --- Dev-хелперы для F9 песочницы ---
        def dev_jump_stage(self, target_stage):
            self.phase = "active"
            self.engaged = True
            self.stage = max(1, min(3, int(target_stage)))
            self.hold_time = 0.0
            self.grace_timer = 0.0
            self.red_exposure = 0.0
            self.danger_low, self.danger_high = self.stage_danger_bounds()
            self.shock_state = "cooldown"
            self.shock_timer = self._schedule_next_shock(first_on_stage=True)
            self.micro_jolt_timer = self._schedule_next_jolt()
            self.vel = 0.0
            tgt, _, _ = self.stage_spec()
            self.psi = tgt
            self.damper_heat = 0.0
            self.damper_overheated = False
            self.damper_lock_timer = 0.0
            self.damper_cd_timer = 0.0
            self._damper_was_on = False
            self._sync_store()
            renpy.restart_interaction()

        def dev_force_shatter(self):
            self.engaged = True
            self._trigger_shatter()
            renpy.restart_interaction()

        def dev_force_win(self):
            self.engaged = True
            self.stage = 3
            self._trigger_release()
            renpy.restart_interaction()


    # ==========================================================================
    # 60 FPS GPU-манометр с цифровыми метками шкалы (0..600 PSI + 314 π)
    # ==========================================================================
    class NexusHydraulicGaugeDisplayable(renpy.Displayable):

        def __init__(self, engine, size=448, **kwargs):
            super(NexusHydraulicGaugeDisplayable, self).__init__(**kwargs)
            self.engine = engine
            self.size = int(size)
            self._solid = Solid("#ffffff", xysize=(self.size, self.size))
            self._label_cache = {}
            for val, txt, col, sz in (
                (0,   "0",   "#ff8a8e", 16),
                (100, "100", "#b8cee8", 16),
                (200, "200", "#c8ddf2", 16),
                (300, "300", "#d8ecff", 16),
                (314, "314", "#ffdf78", 15),
                (400, "400", "#c8ddf2", 16),
                (500, "500", "#ff8a82", 16),
                (600, "600", "#ff685e", 16),
            ):
                self._label_cache[val] = Text(
                    txt,
                    font=UI_FONT_BOLD,
                    size=sz,
                    color=col,
                    outlines=[(1, "#050912cc", 0, 1)],
                    substitute=False,
                )

        def render(self, width, height, st, at):
            eng = self.engine
            eng.tick()

            no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
            no_flash = bool(getattr(persistent, "reduce_flashes", False))
            tgt, tol, _ = eng.stage_spec()
            in_zone = 1.0 if eng.is_in_target() else 0.0
            danger = 1.0 if eng.is_in_danger() else 0.0
            shock_w = 1.0 if eng.shock_state == "warn" else 0.0
            damp_on = 1.0 if eng.is_damper_active() else 0.0

            # Живая микро-дрожь стрелки при опасном давлении или гидроударе
            jitter = 0.0
            if (danger > 0.5 or shock_w > 0.5) and not no_flash and eng.phase == "active":
                jitter = _hy_math.sin(st * 48.0) * (3.2 if danger > 0.5 else 2.0)

            rv = renpy.Render(self.size, self.size)

            if no_gpu:
                # Упрощённый fallback без GPU-шейдера
                bg = renpy.render(Solid("#0e182e", xysize=(self.size, self.size)), self.size, self.size, st, at)
                rv.blit(bg, (0, 0))
            else:
                dial_tf = Transform(
                    self._solid,
                    mesh=True,
                    shader="custom.nexus_hydraulic_gauge",
                    u_psi=float(max(0.0, min(600.0, eng.psi + jitter))),
                    u_target_psi=float(tgt),
                    u_target_tol=float(tol),
                    u_danger_low=float(eng.danger_low),
                    u_danger_high=float(eng.danger_high),
                    u_hold_ratio=float(eng.get_hold_ratio()),
                    u_in_zone=float(in_zone),
                    u_danger=float(danger),
                    u_grace=float(1.0 if eng.grace_timer > 0.0 else 0.0),
                    u_shock_warn=float(shock_w),
                    u_shock_dir=float(eng.shock_dir),
                    u_damper_on=float(damp_on),
                    u_no_flash=1.0 if no_flash else 0.0,
                )
                dr = renpy.render(dial_tf, self.size, self.size, st, at)
                rv.blit(dr, (0, 0))

            # Чёткие цифровые подписи шкалы поверх циферблата
            cx = self.size * 0.5
            cy = self.size * 0.5
            for val, txt_disp in self._label_cache.items():
                deg = -135.0 + (val / 600.0) * 270.0
                rad = _hy_math.radians(deg)
                r_px = self.size * (0.395 if val == 314 else 0.285)
                if val == 314:
                    # Золотая метка 314 чуть правее 300 у самого внешнего кольца
                    rad = _hy_math.radians(deg + 5.0)
                    r_px = self.size * 0.345
                lx = cx + _hy_math.sin(rad) * r_px
                ly = cy - _hy_math.cos(rad) * r_px
                tr = renpy.render(txt_disp, 80, 30, st, at)
                rv.subpixel_blit(tr, (lx - tr.width * 0.5, ly - tr.height * 0.5))

            # Центральная нижняя подпись на циферблате
            sub_lbl = Text(
                "PSI",
                font=UI_FONT_BOLD,
                size=16,
                color="#8cb0d8",
                substitute=False,
            )
            sr = renpy.render(sub_lbl, 80, 30, st, at)
            rv.subpixel_blit(sr, (cx - sr.width * 0.5, cy + self.size * 0.21))

            renpy.redraw(self, 0)
            return rv

        def event(self, ev, x, y, st):
            if ev.type == _hy_pygame.KEYDOWN:
                if ev.key in (_hy_pygame.K_w, _hy_pygame.K_UP, _hy_pygame.K_d, _hy_pygame.K_RIGHT):
                    self.engine.key_hold["pump"] = True
                    if not self.engine.engaged and self.engine.phase == "active":
                        self.engine._engage_rig()
                    raise renpy.IgnoreEvent()
                elif ev.key in (_hy_pygame.K_s, _hy_pygame.K_DOWN, _hy_pygame.K_a, _hy_pygame.K_LEFT):
                    self.engine.key_hold["vent"] = True
                    if not self.engine.engaged and self.engine.phase == "active":
                        self.engine._engage_rig()
                    raise renpy.IgnoreEvent()
                elif ev.key == _hy_pygame.K_SPACE:
                    self.engine.key_hold["damper"] = True
                    if not self.engine.engaged and self.engine.phase == "active":
                        self.engine._engage_rig()
                    raise renpy.IgnoreEvent()
            elif ev.type == _hy_pygame.KEYUP:
                if ev.key in (_hy_pygame.K_w, _hy_pygame.K_UP, _hy_pygame.K_d, _hy_pygame.K_RIGHT):
                    self.engine.key_hold["pump"] = False
                    raise renpy.IgnoreEvent()
                elif ev.key in (_hy_pygame.K_s, _hy_pygame.K_DOWN, _hy_pygame.K_a, _hy_pygame.K_LEFT):
                    self.engine.key_hold["vent"] = False
                    raise renpy.IgnoreEvent()
                elif ev.key == _hy_pygame.K_SPACE:
                    self.engine.key_hold["damper"] = False
                    raise renpy.IgnoreEvent()
            return None

        def visit(self):
            return [self._solid] + list(self._label_cache.values())


    # ==========================================================================
    # Бесшовная кнопка-клапан с честным удержанием ЛКМ (press-and-hold без залипания)
    # ==========================================================================
    class NexusHoldValveDisplayable(renpy.Displayable):

        def __init__(self, engine, role, width, height, **kwargs):
            super(NexusHoldValveDisplayable, self).__init__(**kwargs)
            self.engine = engine
            self.role = role
            self.width = int(width)
            self.height = int(height)

        def render(self, width, height, st, at):
            return renpy.Render(self.width, self.height)

        def event(self, ev, x, y, st):
            if ev.type == _hy_pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if 0 <= x <= self.width and 0 <= y <= self.height:
                    self.engine.set_mouse_hold(self.role, True)
                    renpy.restart_interaction()
                    raise renpy.IgnoreEvent()
            elif ev.type == _hy_pygame.MOUSEBUTTONUP and ev.button == 1:
                if self.engine.mouse_hold.get(self.role, False):
                    self.engine.set_mouse_hold(self.role, False)
                    renpy.restart_interaction()
            return None


    # ==========================================================================
    # Публичный API (совместимость с 4.4-robotics.rpy и песочницей F9)
    # ==========================================================================
    def ch5_hydraulic_init():
        global _ch5_hydraulic_engine
        _ch5_hydraulic_engine = NexusHydraulicEngine()
        return _ch5_hydraulic_engine

    def ch5_hydraulic_get_engine():
        global _ch5_hydraulic_engine
        if _ch5_hydraulic_engine is None:
            _ch5_hydraulic_engine = NexusHydraulicEngine()
        return _ch5_hydraulic_engine

    def ch5_hydraulic_dev_stage(stage_idx):
        ch5_hydraulic_get_engine().dev_jump_stage(stage_idx)

    def ch5_hydraulic_dev_shatter():
        ch5_hydraulic_get_engine().dev_force_shatter()

    def ch5_hydraulic_dev_win():
        ch5_hydraulic_get_engine().dev_force_win()

    def ch5_hydraulic_gameover_kwargs():
        """Возвращает локализованные аргументы для общеигрового экрана show_game_over."""
        return {
            "title": __("АМПУЛА «ЦИТО-В» РАЗДАВЛЕНА"),
            "subtitle": __("СТЕНД №4 · РОБОТОТЕХНИКА  //  УТРАТА БИОРЕАГЕНТА"),
            "reason": __("Стекло ампулы «Цито-В» не выдержало критического перепада давления и лопнуло в стальных клешнях манипулятора."),
            "hint": __("Не выходите за сжимающиеся красные стены и гасите гидроудары короткими нажатиями Демпфера (SPACE), не перегревая его."),
            "tone": "failure",
            "code_tag": "05 // RIG_04_OVERPRESSURE",
            "can_retry": True,
        }


# ==============================================================================
# Главный экран калибровки гидравлики Стенда №4 (`ch5_hydraulic_puzzle_screen`)
# ==============================================================================

screen ch5_hydraulic_puzzle_screen():
    modal True
    zorder 120

    $ _eng = ch5_hydraulic_get_engine()
    default _gauge_disp = None
    default _hold_pump = None
    default _hold_vent = None
    default _hold_damper = None

    if _gauge_disp is None or _gauge_disp.engine is not _eng:
        $ _gauge_disp = NexusHydraulicGaugeDisplayable(_eng, size=448)
        $ _hold_pump = NexusHoldValveDisplayable(_eng, "pump", 418, 102)
        $ _hold_vent = NexusHoldValveDisplayable(_eng, "vent", 418, 102)
        $ _hold_damper = NexusHoldValveDisplayable(_eng, "damper", 418, 134)

    # Лёгкий тик для обновления HUD-цифр и чистого завершения (победа / взрыв ампулы)
    timer 0.06 repeat True action [
        If(_eng.is_ready_to_finish(), Return("released" if _eng.phase == "releasing" else "shattered"), Function(renpy.restart_interaction))
    ]

    key "K_ESCAPE" action Return("abort")
    key "game_menu" action Return("abort")

    $ _danger = _eng.is_in_danger()
    $ _alert_lvl = 0.85 if (_danger or _eng.phase == "shattered") else (0.48 if _eng.shock_state == "warn" else 0.14)
    $ _no_shake = bool(getattr(persistent, "reduce_screen_shake", False))
    $ _tgt, _tol, _req = _eng.stage_spec()
    $ _hold_pct = int(round(_eng.get_hold_ratio() * 100.0))

    use nexus_terminal_backdrop(alert_level=_alert_lvl)

    # Главный корпус промышленного пульта Стенда №4
    fixed:
        align (0.5, 0.52)
        xysize (1540, 860)
        id ("nexus_hyd_body_" + str(_eng.shake_nonce))
        at (nexus_panel_shake_tf if (_eng.shake_nonce > 0 and not _no_shake) else nexus_identity_tf)

        frame:
            background Solid("#ff5448dd" if _danger else NEXUS_BORDER_CYAN)
            padding (2, 2)
            xfill True
            yfill True

            frame:
                background Solid(NEXUS_PANEL_BG)
                padding (28, 18)
                xfill True
                yfill True

                vbox:
                    spacing 14
                    xfill True
                    yfill True

                    # --- 1. Верхняя шапка пульта ---
                    hbox:
                        xfill True
                        yalign 0.5

                        vbox:
                            spacing 2
                            text _("СТЕНД №4 · РОБОТОТЕХНИКА  //  ГИДРАВЛИЧЕСКИЙ КАЛИБРАТОР"):
                                font UI_FONT_DISPLAY_BOLD
                                size 25
                                color NEXUS_TEXT_PRIMARY
                            text _("УДЕРЖИВАЙТЕ НОМИНАЛ 314 PSI (π) — НЕ РАЗДАВИТЕ АМПУЛУ «ЦИТО-В»"):
                                font UI_FONT_MEDIUM
                                size 13
                                color NEXUS_TEXT_MUTED

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 10

                            for _si, _sname in ((1, __("ЭТАП I")), (2, __("ЭТАП II")), (3, __("ЭТАП III · 314"))):
                                $ _sdone = (_eng.stage > _si) or (_eng.phase == "releasing")
                                $ _sact = (_eng.stage == _si and _eng.phase == "active")
                                $ _sbord = "#7ce8a8cc" if _sdone else (NEXUS_ACCENT_GOLD if _sact else NEXUS_BORDER_DIM)
                                $ _sbg = "#112b22ee" if _sdone else ("#2c2411ee" if _sact else "#0d162aee")
                                $ _stxt = (_sname + " · OK") if _sdone else _sname
                                frame:
                                    background Solid(_sbord)
                                    padding (1, 1)
                                    frame:
                                        background Solid(_sbg)
                                        padding (14, 7)
                                        text _stxt font UI_FONT_BOLD size 14 color _sbord substitute False

                            button:
                                style "nexus_skip_btn"
                                action Show(
                                    "minigame_skip_confirm",
                                    title=_("Робототехника: калибровка гидравлики (314 PSI)"),
                                    desc=_("Сегмент калибровки давления будет пропущен: захват сразу отпустит ампулу «Цито-В»."),
                                    confirm_action=[Function(minigame_skip_consume_confirm), Hide("minigame_skip_confirm"), Return("skipped")],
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

                    # --- 2. Строка состояния / предупреждений ---
                    $ _b_col = NEXUS_ACCENT_OK if _eng.banner_tone == "ok" else (NEXUS_ACCENT_ERR if _eng.banner_tone == "err" else (NEXUS_ACCENT_WARN if _eng.banner_tone == "warn" else NEXUS_ACCENT_CYAN))
                    $ _b_bg = "#102a20ee" if _eng.banner_tone == "ok" else ("#321116f0" if _eng.banner_tone == "err" else ("#281e10ee" if _eng.banner_tone == "warn" else "#0f1c34ee"))

                    frame:
                        background Solid(_b_col)
                        padding (1, 1)
                        xfill True
                        frame:
                            background Solid(_b_bg)
                            padding (16, 7)
                            xfill True
                            hbox:
                                xfill True
                                yalign 0.5
                                text _eng.banner_title font UI_FONT_BOLD size 15 color _b_col substitute False
                                text _eng.banner_sub font UI_FONT_BODY size 14 color NEXUS_TEXT_PRIMARY xalign 1.0 substitute False

                    # --- 3. 3-колоночная рабочая зона: Камера Цито-В | GPU-Манометр | Клапаны ---
                    hbox:
                        xfill True
                        ysize 578
                        spacing 24

                        # ЛЕВАЯ КОЛОНКА: Камера зажима ампулы «Цито-В» + целостность + телеметрия
                        frame:
                            background Solid(NEXUS_BORDER_DIM)
                            padding (1, 1)
                            xsize 434
                            yfill True
                            frame:
                                background Solid(NEXUS_CARD_BG)
                                padding (20, 18)
                                xfill True
                                yfill True

                                vbox:
                                    spacing 14
                                    xfill True

                                    hbox:
                                        xfill True
                                        text _("КАМЕРА ЗАЖИМА: АМПУЛА «ЦИТО-В»") font UI_FONT_BOLD size 14 color NEXUS_ACCENT_CYAN
                                        $ _int_pct = int(round(_eng.integrity))
                                        $ _int_col = "#7ce8a8" if _int_pct >= 75 else (NEXUS_ACCENT_GOLD if _int_pct >= 40 else "#ff5c52")
                                        text ("{}%".format(_int_pct)) font UI_FONT_BOLD size 16 color _int_col xalign 1.0 substitute False

                                    # Интерактивная инспекционная камера с живыми стальными клешнями и трещинами
                                    frame:
                                        background Solid("#ff5448bb" if _danger else "#38547eaa")
                                        padding (2, 2)
                                        xsize 390
                                        ysize 212
                                        xalign 0.5

                                        fixed:
                                            xysize (386, 208)
                                            add Solid("#070d1aee", xsize=386, ysize=208)

                                            # Вычисляем сжатие клешней от давления (или раскрытие при победе!)
                                            $ _squeeze = max(-8, min(14, int(round((_eng.psi - HYD_BALANCE["pi_psi"]) / 18.0))))
                                            $ _jaw_shift = int(round(_eng.jaw_open * 44.0)) - _squeeze
                                            $ _crack_lvl = _eng.get_crack_stage()

                                            # Сама ампула «Цито-В» + постоянные слои трещин
                                            if _crack_lvl >= 4:
                                                add "gui/minigames/hydraulic/ampoule_shattered.png" align (0.5, 0.5)
                                            else:
                                                add "gui/minigames/hydraulic/ampoule_cyto_v.png" align (0.5, 0.5)
                                                if _crack_lvl == 1:
                                                    add "gui/minigames/hydraulic/ampoule_crack_1.png" align (0.5, 0.5)
                                                elif _crack_lvl == 2:
                                                    add "gui/minigames/hydraulic/ampoule_crack_2.png" align (0.5, 0.5)
                                                elif _crack_lvl == 3:
                                                    add "gui/minigames/hydraulic/ampoule_crack_3.png" align (0.5, 0.5)

                                            # Левая и правая стальные гидравлические клешни
                                            add "gui/minigames/hydraulic/clamp_jaw_left.png" xpos (12 - _jaw_shift) yalign 0.5
                                            add "gui/minigames/hydraulic/clamp_jaw_right.png" xpos (246 + _jaw_shift) yalign 0.5

                                            # Верхняя техническая подпись камеры
                                            frame:
                                                xpos 10
                                                ypos 8
                                                background Solid("#091122cc")
                                                padding (8, 3)
                                                text ("CYTO-V  ·  {}".format(__("РАЗБИТА") if _crack_lvl >= 4 else (__("ОПАСНОСТЬ") if _danger else __("В ЗАХВАТЕ")))) font UI_FONT_BOLD size 11 color (_int_col) substitute False

                                    # Шкала целостности стекла (без самолечения!)
                                    vbox:
                                        spacing 6
                                        xfill True
                                        hbox:
                                            xfill True
                                            text _("ЦЕЛОСТНОСТЬ СТЕКЛА (НЕ ВОССТАНАВЛИВАЕТСЯ)") font UI_FONT_BOLD size 12 color NEXUS_TEXT_MUTED
                                        fixed:
                                            xysize (390, 18)
                                            add Solid("#091122", xsize=390, ysize=18)
                                            $ _int_w = int(round(390 * max(0.0, min(1.0, _eng.integrity / 100.0))))
                                            if _int_w > 0:
                                                add Solid(_int_col, xsize=_int_w, ysize=18)

                                    frame:
                                        background Solid("#4a74a844")
                                        xfill True
                                        ysize 1
                                        padding (0, 0)

                                    # Цифровое показание давления + параметры процедурного стенда
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        $ _psi_col = "#7ce8a8" if _eng.is_in_target() else ("#ff5c52" if _danger else NEXUS_ACCENT_CYAN)
                                        text ("{:.1f} PSI".format(_eng.psi)) font UI_FONT_DISPLAY_BOLD size 34 color _psi_col substitute False
                                        vbox:
                                            xalign 1.0
                                            spacing 2
                                            text (__("ЦЕЛЬ: {:.0f} ± {:.0f} PSI").format(_tgt, _tol)) font UI_FONT_BOLD size 14 color NEXUS_ACCENT_GOLD xalign 1.0 substitute False
                                            text (__("СКОРОСТЬ: {:+.0f} PSI/с").format(_eng.vel)) font UI_FONT_MEDIUM size 13 color NEXUS_TEXT_SECONDARY xalign 1.0 substitute False

                                    # Блок параметров текущей процедурной сессии
                                    frame:
                                        background Solid("#091122cc")
                                        padding (14, 10)
                                        xfill True
                                        vbox:
                                            spacing 4
                                            xfill True
                                            text _("ПРОФИЛЬ СТЕНДА (ПРОЦЕДУРНЫЙ):") font UI_FONT_BOLD size 12 color NEXUS_ACCENT_CYAN
                                            hbox:
                                                xfill True
                                                text _("Дрейф магистрали:") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED
                                                text (__("{:+.0f} PSI/с²").format(_eng.leak_accel)) font UI_FONT_SEMIBOLD size 13 color NEXUS_TEXT_PRIMARY xalign 1.0 substitute False
                                            hbox:
                                                xfill True
                                                text _("Пульсация насоса:") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED
                                                text (__("{:.2f} Гц").format(_eng.wave_freq)) font UI_FONT_SEMIBOLD size 13 color NEXUS_TEXT_PRIMARY xalign 1.0 substitute False
                                            hbox:
                                                xfill True
                                                text _("Опасные пороги:") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED
                                                text ("< {:.0f}  /  > {:.0f} PSI".format(_eng.danger_low, _eng.danger_high)) font UI_FONT_SEMIBOLD size 13 color ("#ffdf82" if _eng.grace_timer > 0.0 else "#ff8e86") xalign 1.0 substitute False

                        # ЦЕНТРАЛЬНАЯ КОЛОНКА: 60 FPS GPU Аналоговый манометр (0..600 PSI)
                        vbox:
                            xsize 540
                            yalign 0.5
                            spacing 10

                            fixed:
                                xysize (448, 448)
                                xalign 0.5
                                add _gauge_disp align (0.5, 0.5)

                            # Контекстный индикатор: телеграф удара ↑/↓ -> переход этапа -> опасность -> стабилизация
                            $ _z_ok = _eng.is_in_target()
                            $ _sh_warn = (_eng.shock_state == "warn")
                            $ _in_grace = (_eng.grace_timer > 0.0)
                            $ _ind_bg = "#3e1712f2" if _sh_warn else ("#321216ee" if _danger else ("#2a2210ee" if _in_grace else ("#102c22ee" if _z_ok else "#0f1c34ee")))
                            $ _ind_col = "#ffae52" if _sh_warn else ("#ff6e64" if _danger else (NEXUS_ACCENT_GOLD if _in_grace else ("#7ce8a8" if _z_ok else NEXUS_ACCENT_GOLD)))
                            $ _ind_txt = (__("▲ СКАЧОК ВВЕРХ! ЗАЖМИТЕ [SPACE]") if _eng.shock_dir > 0.0 else __("▼ СБРОС ВНИЗ! ЗАЖМИТЕ [SPACE]")) if _sh_warn else (__("ОПАСНАЯ ЗОНА · УРОН СТЕКЛУ!") if _danger else (__("СЖАТИЕ КОРИДОРА · {:.1f} с").format(_eng.grace_timer) if _in_grace else (__("В ЦЕЛЕВОЙ ЗОНЕ · СТАБИЛИЗАЦИЯ {}%").format(_hold_pct) if _z_ok else __("ПОЙМАЙТЕ И УДЕРЖИТЕ {:.0f} PSI").format(_tgt))))
                            frame:
                                xalign 0.5
                                background Solid(_ind_bg)
                                padding (22, 8)
                                text _ind_txt:
                                    font UI_FONT_BOLD
                                    size 15
                                    color _ind_col
                                    substitute False

                        # ПРАВАЯ КОЛОНКА: 3 тактильных клапана Hold-and-Balance + перегрев демпфера
                        frame:
                            background Solid(NEXUS_BORDER_DIM)
                            padding (1, 1)
                            xsize 458
                            yfill True
                            frame:
                                background Solid(NEXUS_CARD_BG)
                                padding (20, 18)
                                xfill True
                                yfill True

                                vbox:
                                    spacing 14
                                    xfill True

                                    text _("ГИДРАВЛИЧЕСКИЕ КЛАПАНЫ (УДЕРЖАНИЕ)") font UI_FONT_BOLD size 14 color NEXUS_ACCENT_CYAN

                                    # 1. КЛАПАН НАГНЕТАНИЯ (+ PSI)
                                    $ _p_on = _eng.is_holding("pump")
                                    fixed:
                                        xysize (418, 102)
                                        frame:
                                            background Solid("#ffdf78ff" if _p_on else "#b89c4acc")
                                            padding (2, 2)
                                            xfill True
                                            yfill True
                                            frame:
                                                background Solid("#3b2f12f2" if _p_on else "#1a1a1aee")
                                                padding (16, 12)
                                                xfill True
                                                yfill True
                                                hbox:
                                                    spacing 14
                                                    yalign 0.5
                                                    xfill True
                                                    add Transform("gui/minigames/hydraulic/ic_valve_pump.png", xysize=(44, 44), matrixcolor=TintMatrix("#ffdf78")) yalign 0.5
                                                    vbox:
                                                        spacing 3
                                                        yalign 0.5
                                                        text _("НАГНЕТАНИЕ (+ PSI)") font UI_FONT_BOLD size 18 color ("#ffffff" if _p_on else "#ffdf82")
                                                        text _("Зажмите для подъёма давления") font UI_FONT_BODY size 13 color NEXUS_TEXT_SECONDARY
                                                    frame:
                                                        xalign 1.0
                                                        yalign 0.5
                                                        background Solid("#2b2412ee")
                                                        padding (10, 6)
                                                        text "W / UP" font UI_FONT_BOLD size 14 color "#ffdf82" substitute False
                                        add _hold_pump

                                    # 2. КЛАПАН СТРАВЛИВАНИЯ (- PSI)
                                    $ _v_on = _eng.is_holding("vent")
                                    fixed:
                                        xysize (418, 102)
                                        frame:
                                            background Solid("#7ce8a8ff" if _v_on else "#4ea87ccc")
                                            padding (2, 2)
                                            xfill True
                                            yfill True
                                            frame:
                                                background Solid("#113a2cf2" if _v_on else "#0f2222ee")
                                                padding (16, 12)
                                                xfill True
                                                yfill True
                                                hbox:
                                                    spacing 14
                                                    yalign 0.5
                                                    xfill True
                                                    add Transform("gui/minigames/hydraulic/ic_valve_vent.png", xysize=(44, 44), matrixcolor=TintMatrix("#7ce8a8")) yalign 0.5
                                                    vbox:
                                                        spacing 3
                                                        yalign 0.5
                                                        text _("СТРАВЛИВАНИЕ (- PSI)") font UI_FONT_BOLD size 18 color ("#ffffff" if _v_on else "#7ce8a8")
                                                        text _("Зажмите для сброса давления") font UI_FONT_BODY size 13 color NEXUS_TEXT_SECONDARY
                                                    frame:
                                                        xalign 1.0
                                                        yalign 0.5
                                                        background Solid("#102c22ee")
                                                        padding (10, 6)
                                                        text "S / DOWN" font UI_FONT_BOLD size 14 color "#7ce8a8" substitute False
                                        add _hold_vent

                                    # 3. ГИДРОДЕМПФЕР [SPACE] + ШКАЛА НАГРЕВА
                                    $ _d_on = _eng.is_damper_active()
                                    $ _d_hot = _eng.damper_overheated
                                    $ _d_cd = (not _d_hot and _eng.damper_cd_timer > 0.0)
                                    $ _d_bord = "#ff5a4eff" if _d_hot else ("#d2a4ffff" if _d_on else ("#6c5b88aa" if _d_cd else "#8660c4cc"))
                                    $ _d_bg = "#381418f2" if _d_hot else ("#2f1c4ef2" if _d_on else ("#141122ee" if _d_cd else "#19132eee"))
                                    fixed:
                                        xysize (418, 134)
                                        frame:
                                            background Solid(_d_bord)
                                            padding (2, 2)
                                            xfill True
                                            yfill True
                                            frame:
                                                background Solid(_d_bg)
                                                padding (16, 12)
                                                xfill True
                                                yfill True
                                                vbox:
                                                    spacing 10
                                                    xfill True
                                                    hbox:
                                                        spacing 14
                                                        yalign 0.5
                                                        xfill True
                                                        add Transform("gui/minigames/hydraulic/ic_valve_damper.png", xysize=(42, 42), matrixcolor=TintMatrix("#ff6e64" if _d_hot else ("#7c6c99" if _d_cd else "#c48bff"))) yalign 0.5
                                                        vbox:
                                                            spacing 2
                                                            yalign 0.5
                                                            text (_("ПЕРЕГРЕВ ДЕМПФЕРА!") if _d_hot else _("ГИДРОДЕМПФЕР")) font UI_FONT_BOLD size 17 color ("#ff8a82" if _d_hot else ("#ffffff" if _d_on else ("#9a8cb5" if _d_cd else "#d4a8ff")))
                                                            text _("Гасит инерцию и гидроудар") font UI_FONT_BODY size 13 color NEXUS_TEXT_SECONDARY
                                                        frame:
                                                            xalign 1.0
                                                            yalign 0.5
                                                            background Solid("#2b2338ee" if _d_cd else "#24173cee")
                                                            padding (10, 6)
                                                            text ("{:.2f}".format(_eng.damper_cd_timer) if _d_cd else "SPACE") font UI_FONT_BOLD size 13 color ("#ffdf82" if _d_cd else "#d4a8ff") substitute False

                                                    # Полоса нагрева демпфера
                                                    vbox:
                                                        spacing 4
                                                        xfill True
                                                        hbox:
                                                            xfill True
                                                            text _("НАГРЕВ ДЕМПФЕРА:") font UI_FONT_BOLD size 11 color NEXUS_TEXT_MUTED
                                                            text ("{}%".format(int(round(_eng.damper_heat)))) font UI_FONT_BOLD size 12 color ("#ff685e" if _d_hot or _eng.damper_heat >= 75 else "#d4a8ff") xalign 1.0 substitute False
                                                        fixed:
                                                            xysize (382, 10)
                                                            add Solid("#090d1a", xsize=382, ysize=10)
                                                            $ _hw = int(round(382 * max(0.0, min(1.0, _eng.damper_heat / 100.0))))
                                                            if _hw > 0:
                                                                add Solid("#ff5c52" if (_d_hot or _eng.damper_heat >= 75) else "#c48bff", xsize=_hw, ysize=10)
                                        add _hold_damper

                                    # Памятка управления
                                    frame:
                                        background Solid("#091122bb")
                                        padding (14, 10)
                                        xfill True
                                        vbox:
                                            spacing 4
                                            text _("• Удерживайте клапаны мышью или клавишами (W/S, UP/DOWN, SPACE).") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED
                                            text (__("• Не держите Демпфер до 100% — при перегреве он отключится на {:.1f} с.").format(HYD_BALANCE["damper_overheat_lock"])) font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED substitute False

                    # --- 4. Нижняя общая шкала стабилизации этапа ---
                    vbox:
                        spacing 6
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text (__("СТАБИЛИЗАЦИЯ ЭТАПА {}/3: {}%").format(_eng.stage, _hold_pct)) font UI_FONT_BOLD size 18 color NEXUS_TEXT_PRIMARY substitute False
                            text (__("НОМИНАЛ ЭТАПА: {:.0f} ± {:.0f} PSI").format(_tgt, _tol)) font UI_FONT_BOLD size 15 color NEXUS_ACCENT_GOLD xalign 1.0 substitute False

                        $ _bar_w = 1480
                        $ _bar_fill = int(round(_bar_w * _eng.get_hold_ratio()))
                        $ _bar_col = "#7ce8a8" if _eng.is_in_target() else NEXUS_ACCENT_GOLD

                        frame:
                            background Solid(NEXUS_BORDER_CYAN)
                            padding (2, 2)
                            xysize (_bar_w + 4, 28)
                            xalign 0.5
                            fixed:
                                xysize (_bar_w, 24)
                                add Solid("#070d1b", xsize=_bar_w, ysize=24)
                                if _bar_fill > 0:
                                    add Solid(_bar_col, xsize=_bar_fill, ysize=24)
