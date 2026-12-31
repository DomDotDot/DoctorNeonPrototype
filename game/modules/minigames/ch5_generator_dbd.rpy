################################################################################
## Глава 5 · Коридор C — Пусковой DbD-генератор (3 хардкорных тумблера)
## Semitone Resonance — 60 FPS GLSL 300 кольцо, 0ms ввод, точная калибровка
##
## Тумблер I  (0%–33%):  Classic DbD — Perfect ДО Good (2.0x / 1.25x / -25%)
## Тумблер II (33%–66%): Glyph       — Нон-стоп игла, Perfect ЦЕНТР (1.5x / 1.125x / -60%)
## Тумблер III(66%–100%):Wiggle      — Статичный маятник 9ч/3ч, Perfect КОНЕЦ (1.75x / 1.0x / -12.5%)
################################################################################

init -5 python:
    import math
    import random as _dbd_rng
    import time as _dbd_time
    import pygame as _dbd_pygame

    # ==========================================================================
    # GLSL 300 GPU-шейдер аутентичного кольца DbD (60 FPS, без алиасинга)
    # Стадия vertex_300 / fragment_300 (строго после renpy.solid на 200)
    # ==========================================================================
    renpy.register_shader("custom.nexus_dbd_wheel",
        glsl=300,
        variables="""
            uniform float u_needle_deg;
            uniform float u_needle_dir;
            uniform float u_needle_vis;
            uniform float u_mode;
            uniform float u_zone_start;
            uniform float u_zone_width;
            uniform float u_perf_start;
            uniform float u_perf_width;
            uniform float u_zone2_start;
            uniform float u_zone2_width;
            uniform float u_perf2_start;
            uniform float u_perf2_width;
            uniform float u_zone2_vis;
            uniform float u_zone_vis;
            uniform float u_flash_type;
            uniform float u_flash_alpha;
            uniform float u_overdrive;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float dbd_ang_dist(float ang, float start_deg) {
                return mod(ang - start_deg + 360.0, 360.0);
            }
        """,
        fragment_300="""
            vec2 p = (v_tex_coord - vec2(0.5, 0.5)) * 2.0;
            float r = sqrt(dot(p, p) + 0.000001);
            float ang = 0.0;
            if (r > 0.0005) {
                ang = mod(degrees(atan(p.x, -p.y)) + 360.0, 360.0);
            }

            float R = 0.68;
            float aa = 0.009;

            // 1. Внешняя мягкая тень + тёмный дымчатый диск (как на референсе DbD)
            float outer_d = max(0.0, r - R);
            float outer_shadow = exp(-(outer_d * outer_d) * 38.0) * 0.72;
            float disk_m = clamp((R - r) / aa + 0.5, 0.0, 1.0);
            float radial_t = 1.0 - clamp(r / R, 0.0, 1.0);
            vec3 disk_col = vec3(0.042, 0.064, 0.112) + vec3(0.036, 0.062, 0.110) * radial_t;

            vec3 col = mix(vec3(0.015, 0.030, 0.060), disk_col, disk_m);
            float alpha = clamp(outer_shadow + disk_m * 0.90, 0.0, 1.0);

            // Тонкие технические риски каждые 15 градусов внутри кольца
            float tick_mod = abs(mod(ang + 7.5, 15.0) - 7.5);
            float tick_a = clamp((0.65 - tick_mod) / 0.35 + 0.5, 0.0, 1.0);
            float tick_r = clamp((0.024 - abs(r - (R - 0.056))) / aa + 0.5, 0.0, 1.0);
            float tick_m = tick_a * tick_r * 0.24;
            col = mix(col, vec3(0.52, 0.74, 0.96), tick_m);

            // 2. Основное тонкое светящееся кольцо
            float ring_d = abs(r - R);
            float ring_m = clamp((0.014 - ring_d) / aa + 0.5, 0.0, 1.0);
            float ring_glow = exp(-(ring_d * ring_d) * 520.0) * (0.30 + u_overdrive * 0.28);

            vec3 ring_tint = mix(vec3(0.56, 0.79, 1.0), vec3(1.0, 0.88, 0.52), u_overdrive * 0.75);
            if (u_flash_alpha > 0.005) {
                if (u_flash_type > 3.5) {
                    // Telegraph warning pulse (ice-amber)
                    ring_tint = mix(ring_tint, vec3(1.0, 0.88, 0.55), u_flash_alpha);
                    ring_glow += exp(-(ring_d * ring_d) * 210.0) * u_flash_alpha * 0.55;
                } else if (u_flash_type > 2.5) {
                    // Miss flash (crimson)
                    ring_tint = mix(ring_tint, vec3(1.0, 0.26, 0.22), u_flash_alpha);
                    ring_glow += exp(-(ring_d * ring_d) * 140.0) * u_flash_alpha * 0.85;
                } else if (u_flash_type > 1.5) {
                    // Perfect flash (radiant gold-white)
                    ring_tint = mix(ring_tint, vec3(1.0, 0.92, 0.58), u_flash_alpha);
                    ring_glow += exp(-(ring_d * ring_d) * 130.0) * u_flash_alpha * 0.90;
                } else if (u_flash_type > 0.5) {
                    // Good flash (emerald-cyan)
                    ring_tint = mix(ring_tint, vec3(0.45, 0.95, 0.68), u_flash_alpha);
                    ring_glow += exp(-(ring_d * ring_d) * 180.0) * u_flash_alpha * 0.55;
                }
            }

            col = clamp(col + ring_tint * ring_glow, 0.0, 1.0);
            col = mix(col, vec3(0.94, 0.97, 1.0), ring_m);
            alpha = max(alpha, max(ring_m, ring_glow));

            // 3. Неактивная противоположная статичная дуга для Wiggle (тумблер III)
            if (u_zone2_vis > 0.01 && u_zone2_width > 0.5) {
                float d2 = dbd_ang_dist(ang, u_zone2_start);
                if (d2 <= u_zone2_width) {
                    float bh = 0.045;
                    float in_b = clamp((bh - ring_d) / aa + 0.5, 0.0, 1.0);
                    float on_r = clamp((0.012 - abs(ring_d - bh)) / aa + 0.5, 0.0, 1.0);
                    float on_a = max(clamp((2.6 - d2) / 0.9 + 0.5, 0.0, 1.0), clamp((2.6 - (u_zone2_width - d2)) / 0.9 + 0.5, 0.0, 1.0));
                    float b_edge = max(on_r, on_a) * in_b * 0.38 * u_zone2_vis;
                    float b_fill = in_b * 0.32 * u_zone2_vis;
                    col = mix(col, vec3(0.08, 0.11, 0.18), b_fill);
                    col = mix(col, vec3(0.46, 0.58, 0.74), b_edge);
                    alpha = max(alpha, max(b_fill, b_edge));
                }
                float dp2 = dbd_ang_dist(ang, u_perf2_start);
                if (dp2 <= u_perf2_width) {
                    float pm2 = clamp((0.052 - ring_d) / aa + 0.5, 0.0, 1.0) * 0.28 * u_zone2_vis;
                    col = mix(col, vec3(0.62, 0.68, 0.78), pm2);
                    alpha = max(alpha, pm2);
                }
            }

            // 4. Активная дуга Good (полая с чёткой белой обводкой) + блок Perfect
            if (u_zone_vis > 0.01 && u_zone_width > 0.5) {
                float dz = dbd_ang_dist(ang, u_zone_start);
                if (dz <= u_zone_width) {
                    float bh = 0.046;
                    float in_b = clamp((bh - ring_d) / aa + 0.5, 0.0, 1.0);
                    float on_r = clamp((0.012 - abs(ring_d - bh)) / aa + 0.5, 0.0, 1.0);
                    float on_a = max(clamp((2.7 - dz) / 0.9 + 0.5, 0.0, 1.0), clamp((2.7 - (u_zone_width - dz)) / 0.9 + 0.5, 0.0, 1.0));
                    float b_fill = in_b * 0.88 * u_zone_vis;
                    float b_edge = max(on_r, on_a) * in_b * u_zone_vis;
                    col = mix(col, vec3(0.11, 0.15, 0.22), b_fill);
                    col = mix(col, vec3(0.88, 0.93, 1.0), b_edge);
                    alpha = max(alpha, max(b_fill, b_edge));
                }

                float dp = dbd_ang_dist(ang, u_perf_start);
                if (dp <= u_perf_width) {
                    float pm = clamp((0.056 - ring_d) / aa + 0.5, 0.0, 1.0) * u_zone_vis;
                    float pg = exp(-(ring_d * ring_d) * 125.0) * 0.55 * u_zone_vis;
                    col = clamp(col + vec3(1.0, 0.88, 0.58) * pg, 0.0, 1.0);
                    col = mix(col, vec3(1.0, 0.99, 0.93), pm);
                    alpha = max(alpha, max(pm, pg));
                }
            }

            // 5. Красная игла DbD со светящимся ядром и направленным шлейфом движения
            if (u_needle_vis > 0.01) {
                float trail_d = (u_needle_dir >= 0.0)
                    ? mod(u_needle_deg - ang + 360.0, 360.0)
                    : mod(ang - u_needle_deg + 360.0, 360.0);

                float in_nr = step(0.24, r) * step(r, R + 0.088);
                if (trail_d <= 38.0 && in_nr > 0.5) {
                    float tf = clamp(1.0 - trail_d / 38.0, 0.0, 1.0);
                    float tm = tf * tf * 0.44 * u_needle_vis;
                    col = clamp(col + vec3(1.0, 0.22, 0.19) * tm, 0.0, 1.0);
                    alpha = max(alpha, tm);
                }

                float rad = radians(u_needle_deg);
                vec2 ndir = vec2(sin(rad), -cos(rad));
                float proj = dot(p, ndir);
                float proj_c = clamp(proj, 0.24, R + 0.088);
                float seg_d = length(p - ndir * proj_c);

                float n_core = clamp((0.015 - seg_d) / aa + 0.5, 0.0, 1.0) * u_needle_vis;
                float n_hot  = clamp((0.0055 - seg_d) / aa + 0.5, 0.0, 1.0) * u_needle_vis;
                float n_glow = exp(-(seg_d * seg_d) * 580.0) * 0.68 * u_needle_vis;

                col = clamp(col + vec3(1.0, 0.25, 0.20) * n_glow, 0.0, 1.0);
                col = mix(col, vec3(1.0, 0.34, 0.26), n_core);
                col = mix(col, vec3(1.0, 0.92, 0.88), n_hot);
                alpha = max(alpha, max(n_core, n_glow));
            }

            // Лёгкая вспышка центра диска при ударе
            if (u_flash_alpha > 0.005 && u_flash_type <= 3.5) {
                float fc = exp(-(r * r) * 3.5) * u_flash_alpha * 0.24 * disk_m;
                vec3 fcol = (u_flash_type > 2.5) ? vec3(1.0, 0.20, 0.18)
                          : ((u_flash_type > 1.5) ? vec3(1.0, 0.90, 0.50) : vec3(0.40, 0.92, 0.65));
                col = clamp(col + fcol * fc, 0.0, 1.0);
            }

            alpha = clamp(alpha, 0.0, 1.0);
            fragment_color = vec4(col * alpha, alpha);
        """
    )


init -2 python:
    # ==========================================================================
    # Константы режимов 3 тумблеров генератора Коридора C
    # ==========================================================================
    DBD_T1_END = 33.3333
    DBD_T2_END = 66.6667

    # Аутентичные DbD-окна Perfect: 33.0 мс (Classic / Glyph) и 26.6 мс (Wiggle)
    DBD_PERFECT_SEC_STD    = 0.033
    DBD_PERFECT_SEC_WIGGLE = 0.0266

    DBD_TUMBLER_CONFIG = {
        1: {
            "mode": "classic",
            "mode_id": 0.0,
            "perfect_mult": 2.0,
            "good_mult": 1.25,
            "miss_penalty": 25.0,
            "omega": 313.0,          # ~1.15 сек / оборот
            "zone_width": 62.0,
            "perf_width": round(313.0 * DBD_PERFECT_SEC_STD, 2),      # 10.33° (~33.0 мс)
            "perf_weight": 1.14,     # Пропорционально 2.0x вкладу (среднее по 3 тумблерам = 1.0)
        },
        2: {
            "mode": "glyph",
            "mode_id": 1.0,
            "perfect_mult": 1.5,
            "good_mult": 1.125,
            "miss_penalty": 60.0,
            "omega": 248.0,          # ~1.45 сек / оборот (непрерывная игла)
            "zone_width": 64.0,
            "perf_width": round(248.0 * DBD_PERFECT_SEC_STD, 2),      # 8.18° (~33.0 мс)
            "perf_weight": 0.86,     # Пропорционально 1.5x вкладу
        },
        3: {
            "mode": "wiggle",
            "mode_id": 2.0,
            "perfect_mult": 1.75,
            "good_mult": 1.0,        # Good не ускоряет — нужно ловить ритм Perfect!
            "miss_penalty": 12.5,
            "omega": 267.0,          # ~1.35 сек / оборот (симметричный маятник)
            "zone_width": 56.0,
            "perf_width": round(267.0 * DBD_PERFECT_SEC_WIGGLE, 2),   # 7.10° (~26.6 мс)
            "perf_weight": 1.00,     # Пропорционально 1.75x вкладу
        },
    }

    # Статичные противоположные дуги Wiggle (3 часа и 9 часов)
    DBD_WIGGLE_RIGHT_START = 62.0
    DBD_WIGGLE_LEFT_START  = 242.0
    DBD_WIGGLE_ZONE_W      = 56.0
    DBD_WIGGLE_PERF_W      = round(267.0 * DBD_PERFECT_SEC_WIGGLE, 2)

    # Несохраняемая ссылка на живой экземпляр движка активного экрана
    _ch5_dbd_engine = None

    def _dbd_compute_perf_start(mode, z0, zw, pw, needle_dir):
        """
        Единый источник истины для расположения зоны Perfect (и для шейдера, и для хитбокса):
          - Classic (T1): Perfect строго ДО Good (в начале дуги по часовой)
          - Glyph   (T2): Perfect строго ПО СЕРЕДИНЕ Good
          - Wiggle  (T3): Perfect строго В ДАЛЬНЕМ КОНЦЕ Good по направлению движения иглы
        """
        if mode == "classic":
            return z0 % 360.0
        elif mode == "glyph":
            return (z0 + (zw - pw) * 0.5) % 360.0
        else:
            if needle_dir >= 0.0:
                return (z0 + zw - pw) % 360.0
            else:
                return z0 % 360.0

    class NexusGeneratorEngine(renpy.store.object):
        """
        Высокоточный движок 3-тумблерного DbD-генератора (60 FPS).
        """

        def __init__(self):
            self.reset()

        def reset(self):
            # Определяем доступный бюджет времени (потолок калибровки 60с — запас сверх 60с остаётся игроку)
            active_t, rem_t, _, _ = nexus_get_timer_state()
            if active_t and rem_t > 1.0:
                t_avail = max(30.0, min(60.0, float(rem_t)))
            else:
                t_avail = 60.0

            # Каждые 10 секунд калиброванного бюджета требуют +1 Perfect (30с->3, 40с->4, 50с->5, 60с->6)
            req_perf = max(3, min(6, int(math.floor(t_avail / 10.0 + 1e-6))))
            self.required_perfects = req_perf

            # Точная 2-уравненная автокалибровка:
            #   Eq1: (N - 1) Perfect + Good за T_avail -> 96.0% (проигрыш!)
            #   Eq2: N Perfect + Good за (T_avail - 10с) -> 100.0% (гарантированные 10с окна в конце!)
            m_good_harm = 3.0 / (1.0 / 1.25 + 1.0 / 1.125 + 1.0 / 1.0)
            r_good = (100.0 - 4.0 * req_perf) / (t_avail + 10.0 * (req_perf - 1))
            self.t_avail = t_avail
            self.base_rate = r_good / m_good_harm
            self.overdrive_window = 6.0

            g_perf = max(6.0, 4.0 + 10.0 * r_good)
            mult_gain = (1.75 - m_good_harm) * self.base_rate * self.overdrive_window
            self.base_perf_surge = max(2.0, g_perf - mult_gain)

            # Основное состояние прогресса (единая хардкорная шкала 0..100 без защёлок)
            self.progress = 0.0
            self.tumbler = 1

            # Текущий множитель скорости и Overdrive
            self.speed_mult = 1.0
            self.overdrive_timer = 0.0
            self.overdrive_mult = 1.0
            self.good_timer = 0.0

            # Статистика
            self.perfect_hits = 0
            self.good_hits = 0
            self.miss_count = 0
            self.streak = 0

            # Геометрия иглы и активной дуги
            self.needle_deg = 0.0
            self.needle_dir = 1.0
            self.needle_vis = 0.0
            self.zone_vis = 0.0
            self.zone_start = 155.0
            self.zone_width = DBD_TUMBLER_CONFIG[1]["zone_width"]
            self.perf_start = 155.0
            self.perf_width = DBD_TUMBLER_CONFIG[1]["perf_width"]

            # Вторая дуга для Wiggle
            self.zone2_vis = 0.0
            self.zone2_start = DBD_WIGGLE_LEFT_START
            self.zone2_width = DBD_WIGGLE_ZONE_W
            self.perf2_start = DBD_WIGGLE_LEFT_START
            self.perf2_width = DBD_WIGGLE_PERF_W
            self.wiggle_target = "right"

            # Точный трекер углового пробега (гарантированный Miss при пропуске конца Good)
            self.zone_traveled = 0.0
            self.zone_exit_dist = 360.0

            # Фаза цикла: "idle" | "telegraph" | "active" | "recoil" | "complete"
            self.phase = "idle"
            self.phase_timer = 0.55

            # Визуальная обратная связь
            self.flash_type = 0.0   # 1=Good, 2=Perfect, 3=Miss, 4=Telegraph
            self.flash_alpha = 0.0
            self.shake_nonce = 0
            self.key_press_anim = 0.0
            self.completed = False
            self.complete_delay = 0.0
            self.abort_requested = False

            self.feedback_title = __("ТУМБЛЕР I · CLASSIC DbD")
            self.feedback_sub = __("Жмите ПРОБЕЛ на идеальном (белом) секторе — минимум {} Perfect!").format(self.required_perfects)
            self.feedback_tone = "info"

            self._last_perf_t = _dbd_time.perf_counter()
            self._sync_store()

        def _sync_store(self):
            store.ch5_dbd_progress = int(round(self.progress))
            store.ch5_dbd_tumbler = self.tumbler
            store.ch5_dbd_speed_mult = self.speed_mult
            store.ch5_dbd_perfect_hits = self.perfect_hits
            store.ch5_dbd_good_hits = self.good_hits
            store.ch5_dbd_miss_count = self.miss_count
            store.ch5_dbd_overdrive_rem = self.overdrive_timer
            store.ch5_dbd_base_rate = self.base_rate
            store.ch5_dbd_required_perfects = self.required_perfects

        def _cfg(self, tumbler=None):
            t = self.tumbler if tumbler is None else tumbler
            return DBD_TUMBLER_CONFIG.get(t, DBD_TUMBLER_CONFIG[1])

        def _set_flash(self, ftype, strength=1.0):
            no_flash = bool(getattr(persistent, "reduce_flashes", False))
            self.flash_type = float(ftype)
            self.flash_alpha = min(0.45, strength) if no_flash else float(strength)

        def _arm_exit_tracker(self):
            """Вычисляет точную положительную угловую дистанцию от иглы до выходного края Good."""
            z0 = self.zone_start % 360.0
            zw = self.zone_width
            a0 = self.needle_deg % 360.0
            if self.needle_dir >= 0.0:
                z_exit = (z0 + zw) % 360.0
                dist = (z_exit - a0) % 360.0
            else:
                z_exit = z0
                dist = (a0 - z_exit) % 360.0
            if dist < 24.0:
                dist += 360.0
            self.zone_traveled = 0.0
            # +2.2° микро-буфер на человеческую границу визуального кадра
            self.zone_exit_dist = dist + 2.2

        def _spawn_classic_zone(self):
            cfg = self._cfg(1)
            self.needle_deg = 0.0
            self.needle_dir = 1.0
            self.zone_width = cfg["zone_width"]
            self.perf_width = cfg["perf_width"]
            self.zone_start = _dbd_rng.uniform(108.0, 272.0)
            self.perf_start = _dbd_compute_perf_start("classic", self.zone_start, self.zone_width, self.perf_width, 1.0)
            self.zone2_vis = 0.0
            self.zone_vis = 1.0
            self._arm_exit_tracker()

        def _spawn_glyph_zone(self):
            cfg = self._cfg(2)
            self.needle_dir = 1.0
            self.zone_width = cfg["zone_width"]
            self.perf_width = cfg["perf_width"]
            # Безопасный угловой зазор впереди по ходу иглы (+125°..+225°)
            offset = _dbd_rng.uniform(125.0, 225.0)
            self.zone_start = (self.needle_deg + offset) % 360.0
            self.perf_start = _dbd_compute_perf_start("glyph", self.zone_start, self.zone_width, self.perf_width, 1.0)
            self.zone2_vis = 0.0
            self.zone_vis = 1.0
            self.needle_vis = 1.0
            self._arm_exit_tracker()

        def _configure_wiggle_target(self, target_side):
            """
            Настраивает статичные противоположные дуги 3ч/9ч:
              - target_side == 'right' -> игла идёт CW (+1), активна Правая, Perfect на дальнем конце [102..118]
              - target_side == 'left'  -> игла идёт CCW (-1), активна Левая, Perfect на дальнем конце [242..258]
            """
            self.wiggle_target = target_side
            self.zone_width = DBD_WIGGLE_ZONE_W
            self.perf_width = DBD_WIGGLE_PERF_W
            self.zone2_width = DBD_WIGGLE_ZONE_W
            self.perf2_width = DBD_WIGGLE_PERF_W

            if target_side == "right":
                self.needle_dir = 1.0
                self.zone_start = DBD_WIGGLE_RIGHT_START
                self.perf_start = _dbd_compute_perf_start("wiggle", self.zone_start, self.zone_width, self.perf_width, 1.0)
                self.zone2_start = DBD_WIGGLE_LEFT_START
                self.perf2_start = _dbd_compute_perf_start("wiggle", self.zone2_start, self.zone2_width, self.perf2_width, -1.0)
            else:
                self.needle_dir = -1.0
                self.zone_start = DBD_WIGGLE_LEFT_START
                self.perf_start = _dbd_compute_perf_start("wiggle", self.zone_start, self.zone_width, self.perf_width, -1.0)
                self.zone2_start = DBD_WIGGLE_RIGHT_START
                self.perf2_start = _dbd_compute_perf_start("wiggle", self.zone2_start, self.zone2_width, self.perf2_width, 1.0)

            self.zone_vis = 1.0
            self.zone2_vis = 1.0
            self.needle_vis = 1.0
            self._arm_exit_tracker()

        def _switch_tumbler(self, new_tumbler, is_downgrade=False):
            old_t = self.tumbler
            if new_tumbler == old_t:
                return
            self.tumbler = new_tumbler

            # Сбрасываем несовместимый множитель Good, но при повышении тумблера
            # адаптируем активный Overdrive к множителю нового тумблера
            new_cfg = self._cfg(new_tumbler)
            if self.overdrive_timer > 0.0 and not is_downgrade:
                self.overdrive_mult = new_cfg["perfect_mult"]
                self.speed_mult = self.overdrive_mult
            elif is_downgrade:
                self.overdrive_timer = 0.0
                self.good_timer = 0.0
                self.speed_mult = 1.0

            if is_downgrade:
                nexus_play_sfx("gen_tumbler_down", volume=0.95, channel="ui_sfx")
                self.feedback_title = __("АВТОМАТ ВЫБИТ! ОТКАТ НА ТУМБЛЕР {}").format(["I", "II", "III"][new_tumbler - 1])
                self.feedback_sub = __("Просадка напряжения сбросила переключённый контур!")
                self.feedback_tone = "err"
            else:
                nexus_play_sfx("gen_tumbler_up", volume=0.95, channel="ui_sfx")
                if new_tumbler == 2:
                    self.feedback_title = __("ТУМБЛЕР II · GLYPH АКТИВЕН")
                    self.feedback_sub = __("Игла не останавливается! Perfect в центре — промах: -60%!")
                elif new_tumbler == 3:
                    self.feedback_title = __("ТУМБЛЕР III · WIGGLE АКТИВЕН")
                    self.feedback_sub = __("Ловите ритм маятника! Perfect в конце дуги, Good не ускоряет.")
                self.feedback_tone = "ok"

            if new_tumbler == 1:
                self.zone_vis = 0.0
                self.zone2_vis = 0.0
                self.needle_vis = 0.0
                self.phase = "recoil" if is_downgrade else "idle"
                self.phase_timer = 0.55
            elif new_tumbler == 2:
                if is_downgrade:
                    self.phase = "recoil"
                    self.phase_timer = 0.40
                    self.zone_vis = 0.0
                    self.zone2_vis = 0.0
                else:
                    if self.needle_vis < 0.5:
                        self.needle_deg = 0.0
                    self.phase = "active"
                    self._spawn_glyph_zone()
            else:
                # Вход в Т3 Wiggle: ставим иглу на 9 часов (270°) для естественного ритм-захода (152° / 0.57с)
                self.needle_deg = 270.0
                self._configure_wiggle_target("right")
                self.phase = "active"

        def _evaluate_tumbler_threshold(self, from_miss=False):
            if self.progress >= DBD_T2_END:
                desired = 3
            elif self.progress >= DBD_T1_END:
                desired = 2
            else:
                desired = 1

            if desired != self.tumbler:
                self._switch_tumbler(desired, is_downgrade=(desired < self.tumbler or from_miss))

        def _apply_miss(self, reason_missed_circle=False):
            cfg = self._cfg()
            pen = cfg["miss_penalty"]
            self.miss_count += 1
            self.streak = 0
            self.overdrive_timer = 0.0
            self.good_timer = 0.0
            self.speed_mult = 1.0
            self.progress = max(0.0, self.progress - pen)
            self._set_flash(3.0, 1.0)
            if not getattr(persistent, "reduce_screen_shake", False):
                self.shake_nonce += 1
            nexus_play_sfx("gen_miss", volume=0.92)

            if reason_missed_circle:
                self.feedback_title = __("ПРОПУСК КРУГА! -{:.1f}%").format(pen).replace(".0%", "%")
            else:
                self.feedback_title = __("ПРОМАХ — КОРОТКОЕ ЗАМЫКАНИЕ! -{:.1f}%").format(pen).replace(".0%", "%")
            self.feedback_sub = __("Скорость сброшена до 1.0x! Срочно добирайте Perfect.")
            self.feedback_tone = "err"

            prev_tumbler = self.tumbler
            self._evaluate_tumbler_threshold(from_miss=True)

            # Если тумблер остался прежним, перезапускаем проверку внутри него
            if self.tumbler == prev_tumbler:
                if self.tumbler == 1:
                    self.phase = "recoil"
                    self.phase_timer = 0.72
                    self.zone_vis = 0.0
                    self.needle_vis = 0.0
                elif self.tumbler == 2:
                    # В Glyph игла продолжает ход после микро-вспышки, спавним новую дугу впереди
                    self._spawn_glyph_zone()
                    self.phase = "active"
                else:
                    # В Wiggle короткая отдача 0.25с с искрой и разворот в обратную сторону
                    self.phase = "recoil"
                    self.phase_timer = 0.25
                    next_side = "left" if self.wiggle_target == "right" else "right"
                    # Ставим иглу с безопасным зазором перед разворотом
                    self.wiggle_target = next_side

            self._sync_store()

        def trigger_hit(self):
            """Вызывается мгновенно при нажатии SPACE / Enter / ЛКМ / Геймпад A."""
            if self.completed or self.abort_requested:
                return
            self.key_press_anim = 1.0

            # Sub-frame дорасчёт позиции иглы к точному perf_counter() нажатия (устраняет 16.7мс лаг 60 FPS)
            self.tick()

            # Вне активного окна проверки (пауза / телеграф / отдача) не штрафуем за случайный ранний клик
            if self.completed or self.abort_requested or self.phase != "active":
                return

            cfg = self._cfg()
            a = self.needle_deg % 360.0

            # Точный DbD-хитбокс Perfect (33 мс / 26.6 мс в Wiggle) + мягкий краевой допуск Good
            tol_perf = 0.25
            tol_good = 1.8
            rel_p = (a - self.perf_start) % 360.0
            in_perfect = (rel_p <= self.perf_width + tol_perf) or (rel_p >= 360.0 - tol_perf)

            rel_g = (a - self.zone_start) % 360.0
            in_good = in_perfect or (rel_g <= self.zone_width + tol_good) or (rel_g >= 360.0 - tol_good)

            if in_perfect:
                self.perfect_hits += 1
                self.streak += 1
                p_mult = cfg["perfect_mult"]
                self.overdrive_mult = p_mult
                self.overdrive_timer = self.overdrive_window
                self.speed_mult = p_mult

                surge = self.base_perf_surge * cfg["perf_weight"]
                self.progress = min(100.0, self.progress + surge)
                self._set_flash(2.0, 1.0)
                nexus_play_sfx("gen_perfect", volume=0.95)

                self.feedback_title = __("PERFECT! OVERDRIVE {:.2f}x").format(p_mult)
                self.feedback_sub = __("Импульс +{:.1f}% · идеальных попаданий: {} / {}+").format(surge, self.perfect_hits, self.required_perfects)
                self.feedback_tone = "perfect"

                if self.progress >= 100.0:
                    self._finish_success()
                    return

                prev_t = self.tumbler
                self._evaluate_tumbler_threshold(from_miss=False)
                if self.tumbler == prev_t:
                    self._advance_after_hit()

            elif in_good:
                self.good_hits += 1
                self.streak = 0
                g_mult = cfg["good_mult"]
                if self.overdrive_timer <= 0.0:
                    self.speed_mult = g_mult
                    self.good_timer = 4.0 if g_mult > 1.0 else 0.0

                self._set_flash(1.0, 0.85)
                nexus_play_sfx("gen_good", volume=0.82)

                if self.tumbler == 3:
                    self.feedback_title = __("GOOD · НЕТ УСКОРЕНИЯ (1.0x)")
                    self.feedback_sub = __("На 3-м тумблере ускоряет только Perfect в конце дуги!")
                    self.feedback_tone = "warn"
                else:
                    self.feedback_title = __("GOOD · СКОРОСТЬ {:.3g}x").format(self.speed_mult)
                    self.feedback_sub = __("Одного Good не хватит — бейте в белый сектор Perfect!")
                    self.feedback_tone = "ok"

                prev_t = self.tumbler
                self._evaluate_tumbler_threshold(from_miss=False)
                if self.tumbler == prev_t:
                    self._advance_after_hit()

            else:
                self._apply_miss(reason_missed_circle=False)
                return

            self._sync_store()

        def _advance_after_hit(self):
            if self.tumbler == 1:
                self.phase = "idle"
                self.phase_timer = 0.62
                self.zone_vis = 0.0
                self.needle_vis = 0.0
            elif self.tumbler == 2:
                # Glyph: игла НЕ останавливается, мгновенно спавним следующую зону впереди!
                self._spawn_glyph_zone()
                self.phase = "active"
            else:
                # Wiggle: игла МГНОВЕННО разворачивается в противоположную сторону!
                next_side = "left" if self.wiggle_target == "right" else "right"
                self._configure_wiggle_target(next_side)
                self.phase = "active"

        def _finish_success(self):
            self.progress = 100.0
            self.completed = True
            self.phase = "complete"
            self.complete_delay = 0.45
            self.zone_vis = 0.0
            self.zone2_vis = 0.0
            self.needle_vis = 0.0
            self._set_flash(2.0, 1.0)
            nexus_play_sfx("gen_complete", volume=1.0)
            self.feedback_title = __("ГЕНЕРАТОР ВЫШЕЛ НА 100% МОЩНОСТИ!")
            self.feedback_sub = __("Контур освещения и переборка Коридора D разблокированы.")
            self.feedback_tone = "perfect"
            self._sync_store()

        def is_ready_to_finish(self):
            return self.completed and (self.complete_delay <= 0.0)

        def dev_jump_progress(self, target_pct):
            """Dev-хелпер для F9 песочницы: мгновенный переход на нужный тумблер."""
            self.progress = max(0.0, min(99.5, float(target_pct)))
            self.overdrive_timer = 0.0
            self.good_timer = 0.0
            self.speed_mult = 1.0
            self._evaluate_tumbler_threshold(from_miss=False)
            self._sync_store()

        def tick(self):
            now = _dbd_time.perf_counter()
            # Ставим симуляцию на паузу, если поверх открыто системное/dev-окно (например F9)
            if (
                renpy.get_screen("dev_minigame_launcher")
                or renpy.get_screen("minigame_skip_confirm")
                or renpy.get_screen("confirm")
                or renpy.get_screen("_preferences")
                or renpy.get_screen("_accessibility")
            ):
                self._last_perf_t = now
                return

            dt = min(0.05, max(0.0, now - self._last_perf_t))
            self._last_perf_t = now

            if self.flash_alpha > 0.0:
                self.flash_alpha = max(0.0, self.flash_alpha - dt * 2.6)
            if self.key_press_anim > 0.0:
                self.key_press_anim = max(0.0, self.key_press_anim - dt * 6.5)

            if self.completed:
                self.complete_delay = max(0.0, self.complete_delay - dt)
                return

            # 1. Обновление таймеров Overdrive / Good
            if self.overdrive_timer > 0.0:
                self.overdrive_timer = max(0.0, self.overdrive_timer - dt)
                if self.overdrive_timer <= 0.0:
                    self.speed_mult = self._cfg()["good_mult"] if self.good_timer > 0.0 else 1.0
            elif self.good_timer > 0.0:
                self.good_timer = max(0.0, self.good_timer - dt)
                if self.good_timer <= 0.0:
                    self.speed_mult = 1.0

            # 2. Пассивный прирост прогресса (калиброванный base_rate * speed_mult)
            if self.phase != "recoil":
                self.progress = min(100.0, self.progress + self.base_rate * self.speed_mult * dt)
                if self.progress >= 100.0:
                    self._finish_success()
                    return
                self._evaluate_tumbler_threshold(from_miss=False)

            # 3. Логика фаз иглы
            if self.phase == "idle":
                self.phase_timer -= dt
                if self.phase_timer <= 0.0:
                    self._spawn_classic_zone()
                    self.needle_vis = 0.0
                    self.phase = "telegraph"
                    self.phase_timer = 0.35
                    self._set_flash(4.0, 0.85)
                    nexus_play_sfx("gen_telegraph", volume=0.85, channel="ui_sfx1")

            elif self.phase == "telegraph":
                self.phase_timer -= dt
                if self.phase_timer <= 0.0:
                    self.needle_deg = 0.0
                    self.needle_vis = 1.0
                    self.phase = "active"
                    self._arm_exit_tracker()

            elif self.phase == "recoil":
                self.phase_timer -= dt
                if self.phase_timer <= 0.0:
                    if self.tumbler == 1:
                        self.phase = "idle"
                        self.phase_timer = 0.35
                    elif self.tumbler == 2:
                        self._spawn_glyph_zone()
                        self.phase = "active"
                    else:
                        # Разворот после промаха на Wiggle
                        if self.wiggle_target == "right":
                            self.needle_deg = 270.0
                        else:
                            self.needle_deg = 90.0
                        self._configure_wiggle_target(self.wiggle_target)
                        self.phase = "active"

            elif self.phase == "active":
                cfg = self._cfg()
                step = cfg["omega"] * dt
                self.needle_deg = (self.needle_deg + self.needle_dir * step) % 360.0
                self.zone_traveled += step

                # Мгновенный Miss при проходе иглой выходного края Good!
                if self.zone_traveled > self.zone_exit_dist:
                    self._apply_miss(reason_missed_circle=True)
                    return

            self._sync_store()


    class NexusGeneratorWheelDisplayable(renpy.Displayable):
        """
        60 FPS обёртка GPU-кольца DbD с мгновенным event-перехватом ввода
        (SPACE / Enter / ЛКМ / геймпад A) без задержки screen-таймера.
        """

        def __init__(self, engine, size=430, **kwargs):
            super(NexusGeneratorWheelDisplayable, self).__init__(**kwargs)
            self.engine = engine
            self.size = int(size)
            self._solid = Solid("#ffffff", xysize=(self.size, self.size))

        def render(self, width, height, st, at):
            eng = self.engine
            eng.tick()

            od_ratio = min(1.0, eng.overdrive_timer / max(0.1, eng.overdrive_window)) if eng.overdrive_timer > 0.0 else 0.0

            wheel_tf = Transform(
                self._solid,
                mesh=True,
                shader="custom.nexus_dbd_wheel",
                u_needle_deg=float(eng.needle_deg),
                u_needle_dir=float(eng.needle_dir),
                u_needle_vis=float(eng.needle_vis),
                u_mode=float(eng._cfg()["mode_id"]),
                u_zone_start=float(eng.zone_start),
                u_zone_width=float(eng.zone_width),
                u_perf_start=float(eng.perf_start),
                u_perf_width=float(eng.perf_width),
                u_zone2_start=float(eng.zone2_start),
                u_zone2_width=float(eng.zone2_width),
                u_perf2_start=float(eng.perf2_start),
                u_perf2_width=float(eng.perf2_width),
                u_zone2_vis=float(eng.zone2_vis),
                u_zone_vis=float(eng.zone_vis),
                u_flash_type=float(eng.flash_type),
                u_flash_alpha=float(eng.flash_alpha),
                u_overdrive=float(od_ratio),
            )

            rv = renpy.Render(self.size, self.size)
            cr = renpy.render(wheel_tf, self.size, self.size, st, at)
            rv.blit(cr, (0, 0))

            # Центральная клавиша [SPACE] / [A] с живым пружинным сжатием при нажатии
            k_scale = 1.0 - 0.12 * eng.key_press_anim
            key_lbl = "A" if nexus_is_gamepad_active() else "SPACE"
            kw = 62 if key_lbl == "A" else 108
            kh = 44

            if eng.flash_alpha > 0.25 and eng.flash_type > 2.5:
                k_bg = "#ff685c"
                k_fg = "#ffffff"
            elif eng.flash_alpha > 0.25 and eng.flash_type > 1.5:
                k_bg = "#ffe48a"
                k_fg = "#161006"
            elif eng.phase == "telegraph":
                k_bg = "#fff2c2"
                k_fg = "#121a2b"
            else:
                k_bg = "#eef5ff"
                k_fg = "#0d1628"

            inner_cap = Window(
                Text(key_lbl, font=UI_FONT_BOLD, size=20, color=k_fg, align=(0.5, 0.5), substitute=False),
                style="empty",
                background=Solid(k_bg),
                xysize=(kw, kh),
                padding=(0, 0),
            )
            outer_cap = Window(
                inner_cap,
                style="empty",
                background=Solid("#80bdf2cc"),
                xysize=(kw + 4, kh + 4),
                padding=(2, 2),
            )
            keycap = Transform(outer_cap, zoom=k_scale, subpixel=True)

            kr = renpy.render(keycap, self.size, self.size, st, at)
            kx = (self.size - kr.width) * 0.5
            ky = (self.size - kr.height) * 0.5
            rv.subpixel_blit(kr, (kx, ky))

            renpy.redraw(self, 0)
            return rv

        def event(self, ev, x, y, st):
            # Мгновенный перехват SPACE / Enter (без OS key-repeat)
            if ev.type == _dbd_pygame.KEYDOWN:
                if ev.key in (_dbd_pygame.K_SPACE, _dbd_pygame.K_RETURN, _dbd_pygame.K_KP_ENTER):
                    if not getattr(ev, "repeat", 0):
                        self.engine.trigger_hit()
                    raise renpy.IgnoreEvent()

            # Геймпад кнопка A / Cross
            if renpy.map_event(ev, "pad_a_press"):
                self.engine.trigger_hit()
                raise renpy.IgnoreEvent()

            # Прямой клик ЛКМ по диску колеса
            if ev.type == _dbd_pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if 0 <= x <= self.size and 0 <= y <= self.size:
                    self.engine.trigger_hit()
                    raise renpy.IgnoreEvent()

            return None

        def visit(self):
            return [self._solid]


    # ==========================================================================
    # Публичный API (100% обратная совместимость с 5.4-corridor-gamma.rpy и F9)
    # ==========================================================================
    def ch5_dbd_init():
        global _ch5_dbd_engine
        _ch5_dbd_engine = NexusGeneratorEngine()
        return _ch5_dbd_engine

    def ch5_dbd_get_engine():
        global _ch5_dbd_engine
        if _ch5_dbd_engine is None:
            _ch5_dbd_engine = NexusGeneratorEngine()
        return _ch5_dbd_engine

    def ch5_dbd_dev_jump(target_pct):
        eng = ch5_dbd_get_engine()
        eng.dev_jump_progress(target_pct)
        renpy.restart_interaction()


# ==============================================================================
# Карточка физического тумблера (Тумблер I / II / III)
# ==============================================================================

screen _nexus_tumbler_card(idx, title, range_txt, spec_line1, spec_line2, active_tumbler):
    $ _is_active = (active_tumbler == idx)
    $ _is_done = (active_tumbler > idx)

    $ _border_col = NEXUS_BORDER_BRIGHT if _is_active else ("#5cc890aa" if _is_done else NEXUS_BORDER_DIM)
    $ _bg_col = NEXUS_CARD_ACTIVE_BG if _is_active else ("#102624dd" if _is_done else NEXUS_CARD_BG)
    $ _led_col = "#72f5b4" if (_is_active or _is_done) else "#384a68"
    $ _knob_col = "#7ad4ff" if _is_active else ("#6ee0a4" if _is_done else "#4c5f7d")
    $ _title_col = NEXUS_TEXT_PRIMARY if _is_active else ("#b8f0d0" if _is_done else NEXUS_TEXT_MUTED)
    $ _sub_col = NEXUS_TEXT_SECONDARY if _is_active else ("#8ec2a8" if _is_done else "#6882a6")

    frame:
        background Solid(_border_col)
        padding (2 if _is_active else 1, 2 if _is_active else 1)
        xsize 430

        frame:
            background Solid(_bg_col)
            padding (16, 14)
            xfill True

            hbox:
                spacing 16
                yalign 0.5
                xfill True

                # Физический корпус тумблера + светодиод состояния
                vbox:
                    spacing 6
                    yalign 0.5
                    xalign 0.5

                    frame:
                        background Solid(_led_col)
                        xysize (12, 12)
                        xalign 0.5
                        padding (0, 0)

                    frame:
                        background Solid("#2a3e60")
                        padding (2, 2)
                        xysize (36, 62)
                        frame:
                            background Solid("#070d1a")
                            padding (3, 3)
                            xfill True
                            yfill True
                            fixed:
                                xfill True
                                yfill True
                                frame:
                                    background Solid(_knob_col)
                                    xfill True
                                    ysize 26
                                    yalign (0.0 if (_is_active or _is_done) else 1.0)
                                    padding (0, 0)

                # Описание режима тумблера
                vbox:
                    spacing 4
                    yalign 0.5
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text title font UI_FONT_BOLD size 19 color _title_col substitute False
                        text range_txt font UI_FONT_SEMIBOLD size 14 color (NEXUS_ACCENT_GOLD if _is_active else _sub_col) xalign 1.0 yalign 0.5 substitute False

                    text spec_line1 font UI_FONT_MEDIUM size 14 color _sub_col substitute False
                    text spec_line2 font UI_FONT_BODY size 13 color _sub_col substitute False


# ==============================================================================
# Главный экран DbD-генератора Коридора C (сохраняет имя `ch5_dbd_generator_screen`)
# ==============================================================================

screen ch5_dbd_generator_screen():
    modal True
    zorder 120

    $ _eng = ch5_dbd_get_engine()
    default _wheel_disp = None
    if _wheel_disp is None or _wheel_disp.engine is not _eng:
        $ _wheel_disp = NexusGeneratorWheelDisplayable(_eng, size=430)

    # Лёгкий тик для обновления HUD-телеметрии, проверки 150с таймера и чистого возврата Return("powered")
    timer 0.08 repeat True action [
        If(getattr(store, "ch5_satellite_timer_active", False), Function(ch5_check_timer_and_jump), NullAction()),
        If(_eng.is_ready_to_finish(), Return("powered"), Function(renpy.restart_interaction)),
    ]

    key "K_ESCAPE" action Return("abort")
    key "game_menu" action Return("abort")

    $ _t_act, _t_rem, _t_dur, _t_rat = nexus_get_timer_state()
    $ _alert_lvl = (1.0 - _t_rat) if _t_act else 0.18
    $ _no_shake = bool(getattr(persistent, "reduce_screen_shake", False))

    use nexus_terminal_backdrop(alert_level=_alert_lvl)

    # Главный корпус терминала «Нексус»
    fixed:
        align (0.5, 0.54)
        xysize (1540, 824)
        id ("nexus_gen_body_" + str(_eng.shake_nonce))
        at (nexus_panel_shake_tf if (_eng.shake_nonce > 0 and not _no_shake) else nexus_identity_tf)

        frame:
            background Solid(NEXUS_BORDER_CYAN)
            padding (2, 2)
            xfill True
            yfill True

            frame:
                background Solid(NEXUS_PANEL_BG)
                padding (34, 26)
                xfill True
                yfill True

                vbox:
                    spacing 18
                    xfill True
                    yfill True

                    # --- 1. Верхняя шапка пульта ---
                    hbox:
                        xfill True
                        yalign 0.5

                        vbox:
                            spacing 2
                            text _("СИЛОВОЙ МОДУЛЬ · КОРИДОР C  //  ПУСКОВОЙ ГЕНЕРАТОР"):
                                font UI_FONT_DISPLAY_BOLD
                                size 28
                                color NEXUS_TEXT_PRIMARY
                            text _("РУЧНОЙ РАЗГОН 3 СИЛОВЫХ КОНТУРОВ — ПРОПУСК ЗОНЫ СЧИТАЕТСЯ ПРОМАХОМ"):
                                font UI_FONT_MEDIUM
                                size 14
                                color NEXUS_TEXT_MUTED

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 12

                            # Бейдж текущей скорости
                            $ _spd_col = NEXUS_ACCENT_GOLD if _eng.overdrive_timer > 0.0 else (NEXUS_ACCENT_OK if _eng.speed_mult > 1.01 else NEXUS_TEXT_SECONDARY)
                            $ _spd_bg = "#2b2514ee" if _eng.overdrive_timer > 0.0 else "#13233eee"
                            frame:
                                background Solid(_spd_col)
                                padding (1, 1)
                                frame:
                                    background Solid(_spd_bg)
                                    padding (18, 9)
                                    text (__("СКОРОСТЬ: {:.2f}x").format(_eng.speed_mult)):
                                        font UI_FONT_BOLD
                                        size 19
                                        color _spd_col
                                        substitute False

                            button:
                                style "nexus_skip_btn"
                                action Show(
                                    "minigame_skip_confirm",
                                    title=_("Коридор C: Пусковой генератор"),
                                    desc=_("Разгон 3 тумблеров генератора будет пропущен, таймер остановится, а проход к Ядру откроется."),
                                    confirm_action=[Function(minigame_skip_consume_confirm), Hide("minigame_skip_confirm"), Return("skipped")],
                                    extra_note=_("Сюжетная сцена после включения прожекторов в Коридоре C проиграется полностью."),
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

                    frame:
                        background Solid("#6aaee844")
                        xfill True
                        ysize 1
                        padding (0, 0)

                    # --- 2. Основная 3-колоночная зона: Тумблеры | Кольцо DbD | Телеметрия ---
                    hbox:
                        xfill True
                        ysize 544
                        spacing 28

                        # Левая колонка: 3 физических тумблера
                        vbox:
                            xsize 434
                            yalign 0.5
                            spacing 12

                            text _("СИЛОВЫЕ ТУМБЛЕРЫ (ПЕРЕКЛЮЧЕНИЕ КАЖДЫЕ 33%)"):
                                font UI_FONT_BOLD
                                size 13
                                color NEXUS_ACCENT_CYAN

                            use _nexus_tumbler_card(
                                1,
                                __("I · CLASSIC DbD"),
                                "0% – 33%",
                                __("Perfect: 2.0x (ДО Good)  ·  Good: 1.25x"),
                                __("Промах или пропуск круга: -25%"),
                                _eng.tumbler,
                            )

                            use _nexus_tumbler_card(
                                2,
                                __("II · GLYPH"),
                                "33% – 66%",
                                __("Непрерывная игла · Perfect: 1.5x (ЦЕНТР)"),
                                __("Good: 1.125x  ·  Промах: -60% (выбивает Т1!)"),
                                _eng.tumbler,
                            )

                            use _nexus_tumbler_card(
                                3,
                                __("III · WIGGLE"),
                                "66% – 100%",
                                __("Статичный маятник · Perfect: 1.75x (КОНЕЦ)"),
                                __("Good: без бонуса  ·  Промах: -12.5%"),
                                _eng.tumbler,
                            )

                        # Центральная колонка: 60 FPS GPU-кольцо DbD
                        vbox:
                            xsize 520
                            yalign 0.5
                            spacing 10

                            fixed:
                                xysize (430, 430)
                                xalign 0.5
                                add _wheel_disp align (0.5, 0.5)

                            button:
                                style "nexus_action_btn"
                                xalign 0.5
                                action Function(_eng.trigger_hit)
                                $ _btn_lbl = __("ЗАМКНУТЬ КОНТАКТ (ГЕЙМПАД A / ПРОБЕЛ)") if nexus_is_gamepad_active() else __("ЗАМКНУТЬ КОНТАКТ (ПРОБЕЛ / КЛИК)")
                                text _btn_lbl style "nexus_action_btn_text" substitute False

                        # Правая колонка: Телеметрия, Overdrive и живой лог обратной связи
                        vbox:
                            xsize 460
                            yalign 0.5
                            spacing 16

                            # Карточка телеметрии
                            frame:
                                background Solid(NEXUS_BORDER_DIM)
                                padding (1, 1)
                                xfill True
                                frame:
                                    background Solid(NEXUS_CARD_BG)
                                    padding (22, 18)
                                    xfill True

                                    vbox:
                                        spacing 12
                                        xfill True

                                        text _("ТЕЛЕМЕТРИЯ КОНТУРА"):
                                            font UI_FONT_BOLD
                                            size 15
                                            color NEXUS_ACCENT_CYAN

                                        hbox:
                                            xfill True
                                            text _("Идеальных попаданий (Perfect):"):
                                                font UI_FONT_MEDIUM
                                                size 15
                                                color NEXUS_TEXT_SECONDARY
                                            $ _req_p = getattr(_eng, "required_perfects", 6)
                                            $ _p_col = NEXUS_ACCENT_OK if _eng.perfect_hits >= _req_p else NEXUS_ACCENT_GOLD
                                            text ("{} / {}+".format(_eng.perfect_hits, _req_p)):
                                                font UI_FONT_BOLD
                                                size 17
                                                color _p_col
                                                xalign 1.0
                                                substitute False

                                        hbox:
                                            xfill True
                                            text _("Хороших / Промахов:"):
                                                font UI_FONT_MEDIUM
                                                size 15
                                                color NEXUS_TEXT_SECONDARY
                                            text ("{}  /  {}".format(_eng.good_hits, _eng.miss_count)):
                                                font UI_FONT_SEMIBOLD
                                                size 16
                                                color (NEXUS_ACCENT_ERR if _eng.miss_count > 0 else NEXUS_TEXT_PRIMARY)
                                                xalign 1.0
                                                substitute False

                                        hbox:
                                            xfill True
                                            text _("Темп набора заряда:"):
                                                font UI_FONT_MEDIUM
                                                size 15
                                                color NEXUS_TEXT_SECONDARY
                                            text (__("{:.2f}% / сек.").format(_eng.base_rate * _eng.speed_mult)):
                                                font UI_FONT_SEMIBOLD
                                                size 16
                                                color _spd_col
                                                xalign 1.0
                                                substitute False

                                        # Полоса окна Overdrive
                                        vbox:
                                            spacing 5
                                            xfill True
                                            hbox:
                                                xfill True
                                                text _("ЗАПАС OVERDRIVE"):
                                                    font UI_FONT_BOLD
                                                    size 13
                                                    color NEXUS_TEXT_MUTED
                                                text ((__("{:.1f} с").format(_eng.overdrive_timer)) if _eng.overdrive_timer > 0.0 else __("НЕ АКТИВЕН")):
                                                    font UI_FONT_BOLD
                                                    size 13
                                                    color (NEXUS_ACCENT_GOLD if _eng.overdrive_timer > 0.0 else NEXUS_TEXT_MUTED)
                                                    xalign 1.0
                                                    substitute False

                                            fixed:
                                                xysize (414, 12)
                                                add Solid("#091122", xsize=414, ysize=12)
                                                $ _od_w = int(414 * min(1.0, _eng.overdrive_timer / max(0.1, _eng.overdrive_window)))
                                                if _od_w > 0:
                                                    add Solid(NEXUS_ACCENT_GOLD, xsize=_od_w, ysize=12)

                            # Карточка живой обратной связи
                            $ _fb_border = NEXUS_ACCENT_GOLD if _eng.feedback_tone == "perfect" else (NEXUS_ACCENT_OK if _eng.feedback_tone == "ok" else (NEXUS_ACCENT_ERR if _eng.feedback_tone == "err" else (NEXUS_ACCENT_WARN if _eng.feedback_tone == "warn" else NEXUS_BORDER_CYAN)))
                            $ _fb_bg = "#2b2310ee" if _eng.feedback_tone == "perfect" else ("#112b22ee" if _eng.feedback_tone == "ok" else ("#2f1215ee" if _eng.feedback_tone == "err" else ("#291d10ee" if _eng.feedback_tone == "warn" else NEXUS_INSET_BG)))

                            frame:
                                background Solid(_fb_border)
                                padding (2, 2)
                                xfill True
                                frame:
                                    background Solid(_fb_bg)
                                    padding (20, 18)
                                    xfill True
                                    yminimum 116
                                    vbox:
                                        spacing 6
                                        yalign 0.5
                                        xfill True
                                        text _eng.feedback_title:
                                            font UI_FONT_BOLD
                                            size 18
                                            color _fb_border
                                            xalign 0.5
                                            text_align 0.5
                                            substitute False
                                        text _eng.feedback_sub:
                                            font UI_FONT_BODY
                                            size 14
                                            color NEXUS_TEXT_PRIMARY
                                            xalign 0.5
                                            text_align 0.5
                                            substitute False

                            # Компактная памятка по механике
                            frame:
                                background Solid("#091122bb")
                                padding (16, 12)
                                xfill True
                                vbox:
                                    spacing 4
                                    text (__("• На одних Good энергии не хватит — нужно минимум {} Perfect.").format(getattr(_eng, "required_perfects", 6))) font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED substitute False
                                    text _("• Штраф за промах снимается с общего заряда и может выбить тумблер назад.") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED

                    # --- 3. Нижняя общая шкала заряда генератора с отметками 33% / 66% ---
                    vbox:
                        spacing 8
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text (__("ОБЩИЙ ЗАРЯД ГЕНЕРАТОРА: {:.1f}%").format(_eng.progress)):
                                font UI_FONT_BOLD
                                size 20
                                color NEXUS_TEXT_PRIMARY
                                substitute False
                            text (__("АКТИВЕН ТУМБЛЕР {}/3").format(_eng.tumbler)):
                                font UI_FONT_BOLD
                                size 16
                                color NEXUS_ACCENT_CYAN
                                xalign 1.0
                                substitute False

                        $ _bar_w = 1468
                        $ _bar_fill = int(round(_bar_w * max(0.0, min(1.0, _eng.progress / 100.0))))
                        $ _bar_col = NEXUS_ACCENT_GOLD if _eng.overdrive_timer > 0.0 else ("#7ce8a8" if _eng.progress >= 99.9 else NEXUS_ACCENT_CYAN)

                        frame:
                            background Solid(NEXUS_BORDER_CYAN)
                            padding (2, 2)
                            xysize (_bar_w + 4, 34)
                            xalign 0.5

                            fixed:
                                xysize (_bar_w, 30)
                                add Solid("#070d1b", xsize=_bar_w, ysize=30)
                                if _bar_fill > 0:
                                    add Solid(_bar_col, xsize=_bar_fill, ysize=30)

                                # Вертикальные засечки переключения тумблеров на 33.3% и 66.7%
                                add Solid("#ffdf82dd", xsize=3, ysize=30) xpos int(_bar_w * (1.0 / 3.0))
                                add Solid("#ffdf82dd", xsize=3, ysize=30) xpos int(_bar_w * (2.0 / 3.0))

                        fixed:
                            xysize (_bar_w, 22)
                            xalign 0.5
                            text _("0% · Т1 CLASSIC") font UI_FONT_MEDIUM size 13 color NEXUS_TEXT_MUTED xpos 0
                            text _("33% · Т2 GLYPH") font UI_FONT_BOLD size 13 color NEXUS_ACCENT_GOLD xpos int(_bar_w * (1.0 / 3.0)) xanchor 0.5
                            text _("66% · Т3 WIGGLE") font UI_FONT_BOLD size 13 color NEXUS_ACCENT_GOLD xpos int(_bar_w * (2.0 / 3.0)) xanchor 0.5
                            text _("100% · ПУСК") font UI_FONT_BOLD size 13 color NEXUS_ACCENT_OK xpos _bar_w xanchor 1.0
