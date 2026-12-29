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
            uniform float u_hold_ratio;
            uniform float u_in_zone;
            uniform float u_danger;
            uniform float u_shock_warn;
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
                // Цветная внешняя дуга опасных и безопасной зон (r = 0.745..0.785)
                float zone_r = clamp((0.020 - abs(r - 0.765)) / aa + 0.5, 0.0, 1.0);
                vec3 zcol = vec3(0.32, 0.64, 0.90);
                if (psi_at_ang < 110.0) {
                    zcol = vec3(0.95, 0.32, 0.38);
                } else if (psi_at_ang > 480.0) {
                    zcol = vec3(1.0, 0.24, 0.20);
                }
                col = mix(col, zcol, zone_r * 0.82);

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
                float spulse = (u_no_flash > 0.5) ? 0.70 : (0.50 + 0.50 * sin(u_time * 16.0));
                float s_ring = clamp((0.032 - abs(r - 0.54)) / aa + 0.5, 0.0, 1.0);
                col = clamp(col + vec3(1.0, 0.72, 0.22) * (s_ring * u_shock_warn * spulse * 0.85), 0.0, 1.0);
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
    # Константы и физический движок калибровки гидравлики (314 PSI / π)
    # ==========================================================================
    HYD_MIN_PSI        = 0.0
    HYD_MAX_PSI        = 600.0
    HYD_DANGER_LOW     = 110.0
    HYD_DANGER_HIGH    = 480.0
    HYD_PI_PSI         = 314.0

    HYD_PUMP_ACCEL     = 220.0
    HYD_VENT_ACCEL     = -235.0
    HYD_BASE_DRAG      = 1.48
    HYD_DAMPER_DRAG    = 8.40
    HYD_MAX_VEL        = 290.0

    HYD_DAMPER_HEAT_R  = 31.0   # %/сек при удержании (~3.2с до перегрева)
    HYD_DAMPER_COOL_R  = 42.0   # %/сек при отпускании
    HYD_OVERHEAT_LOCK  = 1.80   # сек блокировки при 100%

    _ch5_hydraulic_engine = None

    class NexusHydraulicEngine(renpy.store.object):
        """
        60 FPS физический симулятор гидравлического калибратора Стенда №4.
        """

        def __init__(self):
            self.reset()

        def reset(self):
            # Процедурный профиль стенда на каждый заход (реиграбельность!)
            self.start_psi = float(_hy_rng.randint(446, 474))
            self.stage1_target = float(_hy_rng.randint(368, 412))

            # Процедурная утечка или подсос на Этапах 2 и 3
            leak_sign = _hy_rng.choice([-1.0, -1.0, 1.0])  # Чаще утечка вниз, иногда подсос вверх
            self.leak_accel = leak_sign * float(_hy_rng.uniform(20.0, 36.0))
            self.wave_freq = float(_hy_rng.uniform(0.85, 1.38))
            self.wave_amp = float(_hy_rng.uniform(56.0, 82.0))
            self.wave_phase = float(_hy_rng.uniform(0.0, 6.283))

            # Направление и сила телеграфируемого гидроудара на Этапе 3
            self.shock_dir = float(_hy_rng.choice([-1.0, 1.0]))
            self.shock_impulse = 118.0

            # Основное физическое состояние
            self.psi = self.start_psi
            self.vel = 0.0
            self.engaged = False      # Физика и урон стоят на паузе до первого нажатия!
            self.stage = 1            # 1 | 2 | 3
            self.hold_time = 0.0
            self.sim_time = 0.0

            # Целостность стекла ампулы «Цито-В» (100% -> 0%, без самолечения!)
            self.integrity = 100.0
            self._creak_cd = 0.0
            self._valve_sfx_cd = 0.0

            # Гидродемпфер [SPACE] с нагревом и перегревом
            self.damper_heat = 0.0
            self.damper_overheated = False
            self.damper_lock_timer = 0.0
            self._damper_was_on = False

            # Состояние гидроудара на Этапе 3
            self.shock_state = "idle"   # "idle" | "warn" | "done"
            self.shock_timer = 0.0

            # Состояние вводов (клавиатура + удержание ЛКМ + геймпад)
            self.key_hold = {"pump": False, "vent": False, "damper": False}
            self.mouse_hold = {"pump": False, "vent": False, "damper": False}

            # Финальные фазы
            self.phase = "active"       # "active" | "releasing" | "shattered"
            self.phase_timer = 0.0
            self.jaw_open = 0.0         # 0.0 = зажато, 1.0 = разжато при победе
            self.shake_nonce = 0

            self.banner_title = __("ЭТАП I · СБРОС СТОПОРА (ОЖИДАНИЕ КАСАНИЯ)")
            self.banner_sub = __("Удерживайте СТРАВЛИВАНИЕ (S / DOWN), чтобы вывести стрелку в целевую зону. Первый клик запустит контур!")
            self.banner_tone = "info"

            self._last_perf_t = _hy_time.perf_counter()
            self._sync_store()

        def stage_spec(self, stage=None):
            st = self.stage if stage is None else stage
            if st == 1:
                return (self.stage1_target, 24.0, 2.2)
            elif st == 2:
                return (HYD_PI_PSI, 16.0, 2.8)
            else:
                return (HYD_PI_PSI, 10.5, 3.4)

        def is_holding(self, role):
            return bool(self.key_hold.get(role, False) or self.mouse_hold.get(role, False))

        def is_damper_active(self):
            return self.is_holding("damper") and (not self.damper_overheated) and self.phase == "active"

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
            self.banner_title = __("ЭТАП I · СБРОС СТОПОРА — УДЕРЖИВАЙТЕ {:.0f} PSI").format(self.stage1_target)
            self.banner_sub = __("Следите за инерцией стрелки! Красная зона >480 PSI и провал <110 PSI трескают стекло.")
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
            if self.integrity <= 0.0:
                return 4
            if self.integrity < 30.0:
                return 3
            if self.integrity < 55.0:
                return 2
            if self.integrity < 80.0:
                return 1
            return 0

        def get_hold_ratio(self):
            _, _, req = self.stage_spec()
            return max(0.0, min(1.0, self.hold_time / max(0.1, req)))

        def is_in_target(self):
            tgt, tol, _ = self.stage_spec()
            return abs(self.psi - tgt) <= tol

        def is_in_danger(self):
            return (self.psi > HYD_DANGER_HIGH) or (self.psi < HYD_DANGER_LOW)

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

            self.sim_time += dt
            self._creak_cd = max(0.0, self._creak_cd - dt)
            self._valve_sfx_cd = max(0.0, self._valve_sfx_cd - dt)

            # 1. Нагрев / охлаждение гидродемпфера [SPACE]
            if self.damper_overheated:
                self.damper_lock_timer = max(0.0, self.damper_lock_timer - dt)
                self.damper_heat = max(0.0, self.damper_heat - (HYD_DAMPER_COOL_R * 1.15) * dt)
                if self.damper_lock_timer <= 0.0 and self.damper_heat <= 35.0:
                    self.damper_overheated = False

            damper_on = self.is_damper_active()
            if damper_on:
                if not self._damper_was_on:
                    nexus_play_sfx("hyd_damper_engage", volume=0.78, channel="ui_sfx")
                self.damper_heat = min(100.0, self.damper_heat + HYD_DAMPER_HEAT_R * dt)
                if self.damper_heat >= 100.0:
                    self.damper_overheated = True
                    self.damper_lock_timer = HYD_OVERHEAT_LOCK
                    damper_on = False
                    nexus_play_sfx("hyd_damper_overheat", volume=0.90, channel="ui_sfx")
                    self.banner_title = __("ПЕРЕГРЕВ ГИДРОДЕМПФЕРА! ОХЛАЖДЕНИЕ...")
                    self.banner_sub = __("Отпустите демпфер и удерживайте давление вручную на клапанах!")
                    self.banner_tone = "warn"
            else:
                self.damper_heat = max(0.0, self.damper_heat - HYD_DAMPER_COOL_R * dt)
            self._damper_was_on = damper_on

            # 2. Суммарное ускорение давления (клапаны + утечка + волна насоса)
            pump_on = self.is_holding("pump")
            vent_on = self.is_holding("vent")

            accel = 0.0
            if pump_on:
                accel += HYD_PUMP_ACCEL
                if self._valve_sfx_cd <= 0.0:
                    nexus_play_sfx("hyd_valve_pump", volume=0.42, channel="ui_sfx1")
                    self._valve_sfx_cd = 0.22
            if vent_on:
                accel += HYD_VENT_ACCEL
                if self._valve_sfx_cd <= 0.0:
                    nexus_play_sfx("hyd_valve_vent", volume=0.45, channel="ui_sfx1")
                    self._valve_sfx_cd = 0.24

            wave_damp = 0.35 if damper_on else 1.0
            if self.stage == 1:
                accel += (self.leak_accel * 0.32)
                accel += _hy_math.sin(self.sim_time * self.wave_freq * 4.2 + self.wave_phase) * 24.0 * wave_damp
            elif self.stage == 2:
                accel += self.leak_accel
                accel += _hy_math.sin(self.sim_time * self.wave_freq * 6.283 + self.wave_phase) * self.wave_amp * wave_damp
            else:
                accel += self.leak_accel * 1.15
                w1 = _hy_math.sin(self.sim_time * self.wave_freq * 6.283 + self.wave_phase)
                w2 = 0.42 * _hy_math.sin(self.sim_time * self.wave_freq * 11.4 + 1.3)
                accel += (w1 + w2) * (self.wave_amp * 1.18) * wave_damp

            # 3. Телеграф и импульс гидроудара на Этапе 3
            if self.stage == 3:
                if self.shock_state == "idle" and self.get_hold_ratio() >= 0.40:
                    self.shock_state = "warn"
                    self.shock_timer = 1.15
                    nexus_play_sfx("hyd_shock_warn", volume=0.92, channel="ui_sfx")
                    self.banner_title = __("ВНИМАНИЕ: ГИДРОУДАР В МАГИСТРАЛИ! ЗАЖМИТЕ ДЕМПФЕР!")
                    self.banner_sub = __("Через секунду насос даст скачок давления — погасите его демпфером!")
                    self.banner_tone = "err"
                elif self.shock_state == "warn":
                    self.shock_timer -= dt
                    if self.shock_timer <= 0.0:
                        self.shock_state = "done"
                        kick = self.shock_dir * self.shock_impulse * (0.35 if damper_on else 1.0)
                        self.vel += kick
                        if not getattr(persistent, "reduce_screen_shake", False):
                            self.shake_nonce += 1
                        nexus_play_sfx("hyd_damper_overheat", volume=0.72, channel="sound")
                        self.banner_title = __("ГИДРОУДАР ПРОШЁЛ! ДОЖМИТЕ 314 PSI (π)!")
                        self.banner_sub = __("Выравнивайте стрелку обратно в золотое окно 314 ± 10 PSI!")
                        self.banner_tone = "warn"

            # 4. Интеграция скорости и давления с вязким трением / демпфером
            drag = HYD_DAMPER_DRAG if damper_on else HYD_BASE_DRAG
            self.vel += accel * dt
            self.vel *= _hy_math.exp(-drag * dt)
            self.vel = max(-HYD_MAX_VEL, min(HYD_MAX_VEL, self.vel))
            self.psi += self.vel * dt

            if self.psi < HYD_MIN_PSI:
                self.psi = HYD_MIN_PSI
                self.vel = max(0.0, -self.vel * 0.25)
            elif self.psi > HYD_MAX_PSI:
                self.psi = HYD_MAX_PSI
                self.vel = min(0.0, -self.vel * 0.25)

            # 5. Честный урон стеклу ампулы «Цито-В» (без самолечения!)
            if self.psi > HYD_DANGER_HIGH:
                excess = self.psi - HYD_DANGER_HIGH
                drain = 12.0 + 0.28 * excess
                self.integrity = max(0.0, self.integrity - drain * dt)
                if self._creak_cd <= 0.0:
                    nexus_play_sfx("hyd_glass_creak", volume=0.88, channel="sound")
                    self._creak_cd = 0.62
                if self.shock_state != "warn":
                    self.banner_title = __("ОПАСНЫЙ ПЕРЕЖИМ (>480 PSI)! СТЕКЛО ТРЕЩИТ!")
                    self.banner_sub = __("Срочно стравливайте давление (S / DOWN) — ампула не выдержит!")
                    self.banner_tone = "err"
            elif self.psi < HYD_DANGER_LOW:
                deficit = HYD_DANGER_LOW - self.psi
                drain = 12.0 + 0.30 * deficit
                self.integrity = max(0.0, self.integrity - drain * dt)
                if self._creak_cd <= 0.0:
                    nexus_play_sfx("hyd_glass_creak", volume=0.88, channel="sound")
                    self._creak_cd = 0.62
                if self.shock_state != "warn":
                    self.banner_title = __("ПРОВАЛ ДАВЛЕНИЯ (<110 PSI)! СРЫВ КЛЕШНИ!")
                    self.banner_sub = __("Срочно подкачайте давление (W / UP) — клешня роняет ампулу!")
                    self.banner_tone = "err"

            if self.integrity <= 0.0:
                self._trigger_shatter()
                return

            # 6. Накопление удержания в целевом окне и переходы Этап I -> II -> III -> Победа
            tgt, tol, req = self.stage_spec()
            if abs(self.psi - tgt) <= tol:
                self.hold_time = min(req, self.hold_time + dt)
                if self.hold_time >= req:
                    if self.stage < 3:
                        self.stage += 1
                        self.hold_time = 0.0
                        nexus_play_sfx("hyd_stage_lock", volume=0.95, channel="sound")
                        if self.stage == 2:
                            self.banner_title = __("ЭТАП II · ПУЛЬСАЦИЯ НАСОСА — УДЕРЖИТЕ 314 PSI (π)")
                            self.banner_sub = __("Включились волны насоса и утечка. Удерживайте 314 ± 16 PSI в течение 2.8 с!")
                        else:
                            self.banner_title = __("ЭТАП III · ФИКСАЦИЯ 314 PSI (π) — ПРИГОТОВЬТЕСЬ К ГИДРОУДАРУ!")
                            self.banner_sub = __("Точное окно 314 ± 10 PSI. При сигнале тревоги зажмите Демпфер!")
                        self.banner_tone = "ok"
                    else:
                        self._trigger_release()
                        return
            else:
                self.hold_time = max(0.0, self.hold_time - dt * 0.38)

            self._sync_store()

        # --- Dev-хелперы для F9 песочницы ---
        def dev_jump_stage(self, target_stage):
            self.phase = "active"
            self.engaged = True
            self.stage = max(1, min(3, int(target_stage)))
            self.hold_time = 0.0
            self.shock_state = "idle"
            self.shock_timer = 0.0
            self.vel = 0.0
            self.psi = 314.0 if self.stage >= 2 else self.stage1_target
            self.damper_heat = 0.0
            self.damper_overheated = False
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
                    u_hold_ratio=float(eng.get_hold_ratio()),
                    u_in_zone=float(in_zone),
                    u_danger=float(danger),
                    u_shock_warn=float(shock_w),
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
            "hint": __("Удерживайте давление в безопасном коридоре 110–480 PSI и гасите гидроудар Демпфером (SPACE)."),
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
                                            $ _squeeze = max(-8, min(14, int(round((_eng.psi - 314.0) / 18.0))))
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
                                                text "< 110  /  > 480 PSI" font UI_FONT_SEMIBOLD size 13 color "#ff8e86" xalign 1.0 substitute False

                        # ЦЕНТРАЛЬНАЯ КОЛОНКА: 60 FPS GPU Аналоговый манометр (0..600 PSI)
                        vbox:
                            xsize 540
                            yalign 0.5
                            spacing 10

                            fixed:
                                xysize (448, 448)
                                xalign 0.5
                                add _gauge_disp align (0.5, 0.5)

                            # Компактный индикатор нахождения в зоне
                            $ _z_ok = _eng.is_in_target()
                            frame:
                                xalign 0.5
                                background Solid("#102c22ee" if _z_ok else ("#321216ee" if _danger else "#0f1c34ee"))
                                padding (22, 8)
                                text (__("В ЦЕЛЕВОЙ ЗОНЕ · СТАБИЛИЗАЦИЯ {}%").format(_hold_pct) if _z_ok else (__("ОПАСНАЯ ЗОНА · УРОН СТЕКЛУ!") if _danger else __("ПОЙМАЙТЕ И УДЕРЖИТЕ {:.0f} PSI").format(_tgt))):
                                    font UI_FONT_BOLD
                                    size 15
                                    color ("#7ce8a8" if _z_ok else ("#ff6e64" if _danger else NEXUS_ACCENT_GOLD))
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
                                    $ _d_bord = "#ff5a4eff" if _d_hot else ("#d2a4ffff" if _d_on else "#8660c4cc")
                                    $ _d_bg = "#381418f2" if _d_hot else ("#2f1c4ef2" if _d_on else "#19132eee")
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
                                                        add Transform("gui/minigames/hydraulic/ic_valve_damper.png", xysize=(42, 42), matrixcolor=TintMatrix("#ff6e64" if _d_hot else "#c48bff")) yalign 0.5
                                                        vbox:
                                                            spacing 2
                                                            yalign 0.5
                                                            text (_("ПЕРЕГРЕВ ДЕМПФЕРА!") if _d_hot else _("ГИДРОДЕМПФЕР")) font UI_FONT_BOLD size 17 color ("#ff8a82" if _d_hot else ("#ffffff" if _d_on else "#d4a8ff"))
                                                            text _("Гасит инерцию и гидроудар") font UI_FONT_BODY size 13 color NEXUS_TEXT_SECONDARY
                                                        frame:
                                                            xalign 1.0
                                                            yalign 0.5
                                                            background Solid("#24173cee")
                                                            padding (10, 6)
                                                            text "SPACE" font UI_FONT_BOLD size 13 color "#d4a8ff" substitute False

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
                                            text _("• Не держите Демпфер до 100% — при перегреве он отключится на 1.8 с.") font UI_FONT_BODY size 13 color NEXUS_TEXT_MUTED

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
