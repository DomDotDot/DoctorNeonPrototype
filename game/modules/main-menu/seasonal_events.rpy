################################################################################
## Система сезонных ивентов и GPU-атмосферы («Морозное стекло и глубина»)
## Semitone Resonance — Двухуровневое зимне-новогоднее оформление главного меню
##
## Фаза 1 — Зима (1 декабря – конец февраля):
##   - Зимний фон background-6.jpeg для сюжетных этапов level 1..5 (без сакуры/бликов)
##   - 3-слойный объёмный снегопад на GPU с параллаксом мыши и порывами ветра
##   - Деликатный кристаллический иней по краям/углам с эффектом «тёплого курсора»
##
## Фаза 2 — Новогоднее окно (15 декабря – 15 января, поверх зимней фазы):
##   - Праздничный логотип logo3_newyear.png (в главном меню и стартовой заставке)
##   - Мягкие расфокусированные тёплые огни боке на фоне (в том же GPU-проходе)
################################################################################

# Rollback-safe persistent-настройки
default persistent.seasonal_events_enabled = True
default persistent._dev_seasonal_override = None  # None ("auto") | "off" | "winter" | "newyear"


init -2 python:
    import datetime
    import math
    import time as _seasonal_time

    # Общая базовая отметка времени, чтобы анимация не сбрасывалась при смене подменю
    _WINTER_SHADER_EPOCH = _seasonal_time.perf_counter()

    def get_calendar_seasonal_event():
        """
        Определяет сезонный ивент по текущему календарю (или dev-переопределению).
        Возвращает: "none", "winter" или "newyear".
        """
        if config.developer:
            dev_mode = getattr(persistent, "_dev_seasonal_override", None)
            if dev_mode == "off":
                return "none"
            if dev_mode in ("winter", "newyear"):
                return dev_mode

        try:
            now = datetime.datetime.now()
            month = now.month
            day = now.day
        except Exception:
            return "none"

        # Новогоднее окно: 15 декабря – 15 января (включительно)
        if (month == 12 and day >= 15) or (month == 1 and day <= 15):
            return "newyear"

        # Базовая зима: 1 декабря – 28/29 февраля
        if month in (12, 1, 2):
            return "winter"

        return "none"

    def get_active_seasonal_event():
        """
        Возвращает активный сезонный ивент с учётом настройки игрока
        `persistent.seasonal_events_enabled`.
        """
        if not getattr(persistent, "seasonal_events_enabled", True):
            return "none"
        return get_calendar_seasonal_event()

    def is_winter_event_active():
        return get_active_seasonal_event() in ("winter", "newyear")

    def is_newyear_event_active():
        return get_active_seasonal_event() == "newyear"

    def should_use_winter_menu_bg():
        """
        Подменять фон на background-6.jpeg только зимой и только для этапов двора (1..5).
        Новички (level 0 — тёмное дерево) и финал (level 6..7 — пожар/руины) сохраняют свой фон.
        """
        if not is_winter_event_active():
            return False
        lvl = getattr(persistent, "main_menu_level", 0)
        return 1 <= lvl <= 5

    def should_show_winter_atmosphere():
        """
        Показывать GPU-шейдер «Морозное стекло и глубина» зимой на всех этапах,
        кроме горящего замка (level 6), и только при активных GPU-анимациях.
        """
        if not is_winter_event_active():
            return False
        if getattr(persistent, "disable_gpu_animations", False):
            return False
        if getattr(persistent, "main_menu_level", 0) == 6:
            return False
        return True

    def set_dev_seasonal_override(mode):
        """
        Переключатель режима предпросмотра сезонов (строго для config.developer).
        mode: None (Авто), "off" (Обычный), "winter" (Зима), "newyear" (Новый год).
        """
        if not config.developer:
            return
        if mode not in (None, "off", "winter", "newyear"):
            mode = None
        persistent._dev_seasonal_override = mode
        renpy.save_persistent()
        renpy.restart_interaction()


init 5 python:
    # =========================================================================
    # GPU-шейдер «Морозное стекло и глубина» (custom.winter_atmosphere)
    # 1. Новогодние тёплые/ледяные огни боке (при u_festive_amount > 0)
    # 2. 3-слойный объёмный снегопад с глубиной, ветром, кристалликами и параллаксом
    # 3. Деликатный кристаллический иней по краям и углам с подтаиванием у курсора
    # =========================================================================
    renpy.register_shader("custom.winter_atmosphere",
        glsl=100,
        variables="""
            uniform float u_winter_time;
            uniform vec2 u_mouse_uv;
            uniform vec2 u_parallax_xy;
            uniform float u_aspect;
            uniform float u_snow_strength;
            uniform float u_frost_strength;
            uniform float u_festive_amount;
            uniform float u_dark_bg;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float wm_hash21(vec2 p) {
                p = fract(p * vec2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return fract(p.x * p.y);
            }

            vec2 wm_hash22(vec2 p) {
                vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
                p3 += dot(p3, p3.yzx + 33.33);
                return fract((p3.xx + p3.yz) * p3.zy);
            }

            float wm_noise(vec2 p) {
                vec2 i = floor(p);
                vec2 f = fract(p);
                vec2 u = f * f * (3.0 - 2.0 * f);
                float a = wm_hash21(i);
                float b = wm_hash21(i + vec2(1.0, 0.0));
                float c = wm_hash21(i + vec2(0.0, 1.0));
                float d = wm_hash21(i + vec2(1.0, 1.0));
                return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
            }

            // Кристаллический ridged-fBm шум для органических узоров инея на стекле
            float wm_frost_fbm(vec2 p) {
                float value = 0.0;
                float amp = 0.52;
                float ridge = 0.0;
                mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
                for (int i = 0; i < 4; i++) {
                    float n = wm_noise(p);
                    float r = 1.0 - abs(n * 2.0 - 1.0);
                    r = r * r;
                    value += n * amp * 0.55;
                    ridge += r * amp * 0.55;
                    p = rot * p * 2.12 + vec2(7.3, 13.1);
                    amp *= 0.50;
                }
                return clamp(value + ridge * 0.72, 0.0, 1.0);
            }

            // Один слой процедурного объёмного снега с 3x3 окрестностью (без обрезки по ячейкам)
            // crystal_mode: 0.0 = мягкий/боке, 1.0 = лёгкая 6-лучевая кристаллическая искра
            float wm_snow_layer(
                vec2 p,
                float t,
                float scale,
                float fall_speed,
                float wind_strength,
                float density,
                float radius_min,
                float radius_max,
                float softness,
                float crystal_mode,
                float seed_offset
            ) {
                // Порывистый боковой ветер + вертикальное падение вниз (y растёт вниз)
                float gust = sin(t * 0.31 + seed_offset) * 0.55 + cos(t * 0.67 + seed_offset * 1.7) * 0.25;
                vec2 q = p * scale;
                q.y -= t * fall_speed * scale;
                q.x -= t * (0.045 + wind_strength * 0.06) * scale + gust * wind_strength * 0.65;

                vec2 cell = floor(q);
                vec2 local = fract(q);
                float accum = 0.0;

                for (int dy = -1; dy <= 1; dy++) {
                    for (int dx = -1; dx <= 1; dx++) {
                        vec2 neighbor = vec2(float(dx), float(dy));
                        vec2 id = cell + neighbor;
                        vec2 rnd = wm_hash22(id + vec2(seed_offset, seed_offset * 2.31));
                        float spawn = wm_hash21(id * 1.37 + vec2(seed_offset * 3.1, 17.9));

                        if (spawn < density) {
                            float phase = rnd.x * 6.28318;
                            float sway_freq = 0.75 + rnd.y * 1.15;
                            vec2 offset = vec2(
                                0.18 + 0.64 * rnd.x + sin(t * sway_freq + phase) * 0.22,
                                0.18 + 0.64 * rnd.y + cos(t * sway_freq * 0.65 + phase) * 0.10
                            );

                            vec2 diff = neighbor + offset - local;
                            float dist = length(diff);
                            float size_t = fract(spawn * 17.31);
                            float rad = mix(radius_min, radius_max, size_t);

                            float flake = smoothstep(rad, rad * softness, dist);

                            if (crystal_mode > 0.5 && dist < rad * 1.15 && dist > 0.0005) {
                                float ang = atan(diff.y, diff.x) + t * (0.45 + rnd.x * 0.8) * (rnd.y > 0.5 ? 1.0 : -1.0);
                                float star = 0.5 + 0.5 * cos(ang * 6.0);
                                float glint = smoothstep(rad * 1.10, rad * 0.12, dist) * (star * star) * 0.45;
                                float tw = 0.5 + 0.5 * sin(t * 2.8 + phase * 2.0);
                                float tw2 = tw * tw;
                                float twinkle = 0.78 + 0.22 * (tw2 * tw2);
                                flake = clamp((flake + glint) * twinkle, 0.0, 1.0);
                            }

                            float brightness = 0.58 + 0.42 * fract(spawn * 43.17);
                            accum = max(accum, flake * brightness);
                        }
                    }
                }
                return accum;
            }

            // Процедурный слой мягких расфокусированных праздничных огней боке
            vec4 wm_bokeh_layer(vec2 p, float t, float scale, float density, float seed_offset) {
                vec2 q = p * scale;
                // Еле заметный восходящий тёплый дрейф
                q.y += t * 0.035 * scale;
                q.x += sin(t * 0.18 + seed_offset) * 0.18;

                vec2 cell = floor(q);
                vec2 local = fract(q);

                vec3 col_sum = vec3(0.0);
                float alpha_sum = 0.0;

                for (int dy = -1; dy <= 1; dy++) {
                    for (int dx = -1; dx <= 1; dx++) {
                        vec2 neighbor = vec2(float(dx), float(dy));
                        vec2 id = cell + neighbor;
                        float spawn = wm_hash21(id * 2.13 + vec2(seed_offset, 9.4));

                        if (spawn < density) {
                            vec2 rnd = wm_hash22(id + vec2(seed_offset * 1.9, 4.7));
                            float phase = rnd.x * 6.28318;
                            vec2 center = vec2(
                                0.15 + 0.70 * rnd.x + sin(t * (0.35 + rnd.y * 0.35) + phase) * 0.14,
                                0.15 + 0.70 * rnd.y + cos(t * (0.28 + rnd.x * 0.30) + phase) * 0.12
                            );

                            float dist = length(neighbor + center - local);
                            float rad = mix(0.22, 0.44, fract(spawn * 19.7));

                            // Мягкий оптический диск боке + деликатный светящийся ободок линзы
                            float disc = smoothstep(rad, rad * 0.25, dist);
                            float rim = smoothstep(rad, rad * 0.76, dist) * smoothstep(rad * 0.42, rad * 0.76, dist) * 0.38;
                            float shape = clamp(disc * 0.78 + rim, 0.0, 1.0);

                            // Медленное живое «дыхание» огоньков
                            float pulse = 0.38 + 0.62 * (0.5 + 0.5 * sin(t * (0.65 + rnd.y * 0.95) + phase));
                            float w = shape * pulse;

                            // Палитра: тёплое золото, мягкий янтарь, шампань и немного ледяного голубого
                            float tone = fract(spawn * 37.9);
                            vec3 light_col;
                            if (tone < 0.42) {
                                light_col = vec3(1.00, 0.83, 0.48); // Тёплое золото
                            } else if (tone < 0.72) {
                                light_col = vec3(1.00, 0.67, 0.36); // Уютный янтарь
                            } else if (tone < 0.86) {
                                light_col = vec3(1.00, 0.93, 0.76); // Шампань
                            } else {
                                light_col = vec3(0.62, 0.86, 1.00); // Ледяной акцент гортензии
                            }

                            col_sum += light_col * w;
                            alpha_sum = max(alpha_sum, w);
                        }
                    }
                }
                return vec4(col_sum, alpha_sum);
            }
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            vec2 p = vec2(uv.x * u_aspect, uv.y);
            float t = u_winter_time;

            vec3 out_premul = vec3(0.0);
            float out_alpha = 0.0;

            // =================================================================
            // 1. ПРАЗДНИЧНЫЕ ТЁПЛЫЕ ОГНИ БОКЕ (Новогоднее окно: 15 дек – 15 янв)
            // =================================================================
            if (u_festive_amount > 0.005) {
                // Концентрируем огни в верхней и правой зоне фона (не мешаем сайдбару слева)
                float right_mask = smoothstep(0.18, 0.52, uv.x);
                float top_mask = smoothstep(0.88, 0.06, uv.y);
                float zone_mask = clamp(right_mask * (0.45 + 0.55 * top_mask) + smoothstep(0.55, 0.0, uv.y) * 0.28, 0.0, 1.0);

                vec2 bp1 = p + u_parallax_xy * 0.045;
                vec2 bp2 = p + u_parallax_xy * 0.085;

                vec4 bokeh_far = wm_bokeh_layer(bp1, t * 0.85, 3.6, 0.34, 11.3);
                vec4 bokeh_near = wm_bokeh_layer(bp2, t * 1.05, 5.4, 0.24, 29.7);

                float bokeh_boost = mix(0.28, 0.36, u_dark_bg) * u_festive_amount * zone_mask;
                vec3 bokeh_rgb = (bokeh_far.rgb * 0.70 + bokeh_near.rgb * 0.55) * bokeh_boost;
                float bokeh_a = clamp((bokeh_far.a * 0.55 + bokeh_near.a * 0.45) * bokeh_boost, 0.0, 0.42);

                // Мягкое оптическое свечение (полу-аддитивный вклад)
                out_premul += bokeh_rgb;
                out_alpha = clamp(out_alpha + bokeh_a * 0.45, 0.0, 1.0);
            }

            // =================================================================
            // 2. 3-СЛОЙНЫЙ ОБЪЁМНЫЙ СНЕГОПАД С ГЛУБИНОЙ И ПАРАЛЛАКСОМ
            // =================================================================
            if (u_snow_strength > 0.005) {
                // Дальний план: мягкая пороша
                float snow_far = wm_snow_layer(
                    p + u_parallax_xy * 0.014,
                    t, 16.5, 0.052, 0.35, 0.52,
                    0.055, 0.105, 0.18, 0.0, 1.7
                );

                // Средний план: мерцающие кристаллические снежинки
                float snow_mid = wm_snow_layer(
                    p + u_parallax_xy * 0.036,
                    t, 9.6, 0.092, 0.65, 0.44,
                    0.070, 0.145, 0.28, 1.0, 7.3
                );

                // Передний план: редкие крупные мягкие боке-снежинки в расфокусе
                float snow_near = wm_snow_layer(
                    p + u_parallax_xy * 0.082,
                    t, 4.4, 0.155, 0.90, 0.23,
                    0.130, 0.245, 0.06, 0.0, 19.1
                );

                // Адаптивная яркость и оттенок для тёмного (bg-1) и светлого (bg-6) фона
                float far_a = snow_far * mix(0.36, 0.28, u_dark_bg);
                float mid_a = snow_mid * mix(0.76, 0.62, u_dark_bg);
                float near_a = snow_near * mix(0.30, 0.22, u_dark_bg);

                vec3 far_col = mix(vec3(0.88, 0.94, 1.00), vec3(0.68, 0.86, 1.00), u_dark_bg);
                vec3 mid_col = mix(vec3(0.97, 0.99, 1.00), vec3(0.84, 0.94, 1.00), u_dark_bg);
                vec3 near_col = mix(vec3(0.92, 0.96, 1.00), vec3(0.75, 0.90, 1.00), u_dark_bg);

                float snow_a = clamp((far_a + mid_a + near_a) * u_snow_strength, 0.0, 0.88);
                vec3 snow_rgb = (far_col * far_a + mid_col * mid_a + near_col * near_a) / max(far_a + mid_a + near_a, 0.001);

                out_premul = snow_rgb * snow_a + out_premul * (1.0 - snow_a);
                out_alpha = snow_a + out_alpha * (1.0 - snow_a);
            }

            // =================================================================
            // 3. МОРОЗНЫЙ ИНЕЙ ПО КРАЯМ/УГЛАМ + «ТЁПЛЫЙ КУРСОР»
            // =================================================================
            if (u_frost_strength > 0.005) {
                // Угловая и кромочная маска (центр и зона текста остаются чистыми)
                vec2 edge_v = min(uv, 1.0 - uv);
                float border_x = smoothstep(0.11, 0.0, edge_v.x);
                float border_y = smoothstep(0.13, 0.0, edge_v.y);
                float edge_band = max(border_x * 0.72, border_y * 0.85);

                vec2 corner_vec = abs(uv - vec2(0.5, 0.5)) * 2.0;
                float corner_rad = length(corner_vec * vec2(1.0, 1.02));
                float corner_mask = smoothstep(0.86, 1.42, corner_rad);

                // Ослабляем кромку вдоль середины левого сайдбара, оставляя аккуратные углы
                float sidebar_protect = 1.0 - (smoothstep(0.30, 0.06, uv.x) * smoothstep(0.04, 0.22, uv.y) * smoothstep(0.96, 0.78, uv.y) * 0.55);

                float base_frame = clamp((corner_mask * 0.95 + edge_band * 0.65) * sidebar_protect, 0.0, 1.0);

                if (base_frame > 0.005) {
                    // Органические кристаллические разводы инея
                    vec2 fp = p * 5.2 + u_parallax_xy * 0.012;
                    float crystal_tex = wm_frost_fbm(fp);
                    float fine_tex = wm_noise(p * 26.0);

                    // Формируем морозную кромку с органическим зубчатым краем
                    float frost_shape = smoothstep(0.28, 0.88, base_frame * 0.82 + crystal_tex * 0.42);
                    float crystal_detail = mix(0.62, 1.0, crystal_tex) * (0.85 + 0.15 * fine_tex);

                    // Эффект «Тёплый курсор»: иней мягко подтаивает рядом с мышкой
                    float mouse_dist = length((uv - u_mouse_uv) * vec2(u_aspect, 1.0));
                    float noisy_dist = mouse_dist + (crystal_tex - 0.5) * 0.065;
                    float melt_mask = smoothstep(0.06, 0.21, noisy_dist);

                    // Тонкий влажно-ледяной отблеск на кромке подтаивания
                    float melt_rim = smoothstep(0.05, 0.13, noisy_dist) * smoothstep(0.24, 0.13, noisy_dist) * frost_shape;

                    // Тихое морозное мерцание кристалликов
                    float sparkle_n = wm_noise(p * 48.0 + vec2(t * 0.05, -t * 0.03));
                    float sparkle = smoothstep(0.80, 0.98, sparkle_n) * (0.45 + 0.55 * sin(t * 2.2 + uv.x * 30.0 + uv.y * 24.0 + u_parallax_xy.x * 8.0));

                    float frost_a = frost_shape * crystal_detail * melt_mask * u_frost_strength * mix(0.46, 0.38, u_dark_bg);
                    frost_a = clamp(frost_a + melt_rim * 0.10 * u_frost_strength, 0.0, 0.62);

                    vec3 ice_base = mix(vec3(0.76, 0.90, 1.00), vec3(0.56, 0.80, 0.98), u_dark_bg);
                    vec3 ice_bright = vec3(0.94, 0.98, 1.00);
                    vec3 frost_rgb = mix(ice_base, ice_bright, clamp(crystal_tex * 0.70 + sparkle * 0.75 + melt_rim * 0.45, 0.0, 1.0));

                    out_premul = frost_rgb * frost_a + out_premul * (1.0 - frost_a);
                    out_alpha = frost_a + out_alpha * (1.0 - frost_a);
                }
            }

            gl_FragColor = vec4(clamp(out_premul, 0.0, 1.0), clamp(out_alpha, 0.0, 1.0));
        """
    )


init -1 python:
    class WinterAtmosphereUpdater(object):
        """
        ATL-контроллер шейдера custom.winter_atmosphere:
        - Непрерывное время через perf_counter
        - Плавная инерция координат мыши для параллакса и «тёплого курсора»
        - Автоматическая адаптация контраста под текущий этап главного меню
        """
        def __init__(self):
            self.mouse_u = 0.5
            self.mouse_v = 0.5
            self.parallax_x = 0.0
            self.parallax_y = 0.0
            self.last_time = None
            self.has_mouse_moved = False

        def __call__(self, trans, st, at):
            if getattr(persistent, "disable_gpu_animations", False) or not should_show_winter_atmosphere():
                trans.u_snow_strength = 0.0
                trans.u_frost_strength = 0.0
                trans.u_festive_amount = 0.0
                return 0.15

            now = _seasonal_time.perf_counter()
            if self.last_time is None:
                dt = 0.016
            else:
                dt = max(0.001, min(now - self.last_time, 0.05))
            self.last_time = now

            sw = float(config.screen_width)
            sh = float(config.screen_height)
            raw_x, raw_y = renpy.get_mouse_pos()

            # Пока курсор не двигался (в точке 0,0 при старте), держим «тёплую точку» в центре
            if not self.has_mouse_moved and (raw_x > 2 or raw_y > 2):
                self.has_mouse_moved = True

            if self.has_mouse_moved:
                target_u = max(0.0, min(float(raw_x) / sw, 1.0))
                target_v = max(0.0, min(float(raw_y) / sh, 1.0))
            else:
                target_u = 0.5
                target_v = 0.5

            target_px = target_u - 0.5
            target_py = target_v - 0.5

            # Плавное сглаживание (отдельно для параллакса и для таяния инея)
            smooth_mouse = 1.0 - math.exp(-10.0 * dt)
            smooth_parallax = 1.0 - math.exp(-7.5 * dt)

            self.mouse_u += (target_u - self.mouse_u) * smooth_mouse
            self.mouse_v += (target_v - self.mouse_v) * smooth_mouse
            self.parallax_x += (target_px - self.parallax_x) * smooth_parallax
            self.parallax_y += (target_py - self.parallax_y) * smooth_parallax

            lvl = getattr(persistent, "main_menu_level", 0)
            is_dark = 1.0 if lvl <= 0 else 0.0

            if lvl <= 0:
                snow_s = 0.80
                frost_s = 0.78
            elif lvl >= 7:
                snow_s = 0.68
                frost_s = 0.60
            else:
                snow_s = 1.00
                frost_s = 0.88

            trans.u_winter_time = now - _WINTER_SHADER_EPOCH
            trans.u_mouse_uv = (self.mouse_u, self.mouse_v)
            trans.u_parallax_xy = (self.parallax_x, self.parallax_y)
            trans.u_aspect = sw / max(sh, 1.0)
            trans.u_snow_strength = snow_s
            trans.u_frost_strength = frost_s
            trans.u_festive_amount = 1.0 if is_newyear_event_active() else 0.0
            trans.u_dark_bg = is_dark
            return 0

    def winter_atmosphere_func():
        return WinterAtmosphereUpdater()


transform winter_atmosphere_tf:
    mesh True
    shader "custom.winter_atmosphere"
    u_winter_time 0.0
    u_mouse_uv (0.5, 0.5)
    u_parallax_xy (0.0, 0.0)
    u_aspect 1.7778
    u_snow_strength 1.0
    u_frost_strength 0.85
    u_festive_amount 0.0
    u_dark_bg 0.0
    function winter_atmosphere_func()


screen winter_menu_atmosphere():
    add Solid("#ffffff"):
        xsize config.screen_width
        ysize config.screen_height
        at winter_atmosphere_tf
