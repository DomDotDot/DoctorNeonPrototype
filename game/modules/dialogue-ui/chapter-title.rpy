################################################################################
## Экран титула главы (Chapter Intro Screen)
## Semitone Resonance — «Сумеречная гортензия» и живая водная GPU-волна
##
## Совместимый API:
##   call screen chapter_screen(chapter_text, title_text, subtitle_text=None,
##                              bg_color=None, accent_color=None, theme=None)
##
## - По умолчанию использует палитру главного меню «Сумеречная гортензия».
## - Поддерживает пресеты theme=("twilight"|"crimson"|"amber"|"violet"|"emerald"|"ash")
##   и произвольные hex-цвета bg_color / accent_color (с автоподбором гармонии).
## - Вместо 6000x4500 wave_wipe.png использует аппаратный GPU-шейдер живой воды
##   с каустикой, турбулентным гребнем и пеной (0 МБ тяжёлых текстур).
################################################################################

## Глобальный переход (сохранён ради обратной совместимости со скриптами/модами)
define chapter_wave_dissolve = ImageDissolve("gui/wave_mask.png", 0.85, ramplen=128)


## 1. Пресеты и резолвер цветовых тем экрана главы #############################

init -2 python:
    import colorsys
    import math
    import time as _chapter_time

    CHAPTER_SCREEN_THEMES = {
        "twilight": {
            "bg_deep": "#040a17",
            "bg_mid": "#0d1e3e",
            "glow": "#5298f5",
            "accent": "#9cd5ff",
            "subtitle": "#c4d8f2",
            "use_native_crest": True,
        },
        "crimson": {
            "bg_deep": "#120408",
            "bg_mid": "#2c0c17",
            "glow": "#e11d48",
            "accent": "#fda4af",
            "subtitle": "#f3cfd5",
            "use_native_crest": False,
        },
        "amber": {
            "bg_deep": "#120b04",
            "bg_mid": "#2b1b0a",
            "glow": "#f59e0b",
            "accent": "#fcd34d",
            "subtitle": "#f5e1be",
            "use_native_crest": False,
        },
        "violet": {
            "bg_deep": "#0b0618",
            "bg_mid": "#20113d",
            "glow": "#9333ea",
            "accent": "#d8b4fe",
            "subtitle": "#dfd1f5",
            "use_native_crest": False,
        },
        "emerald": {
            "bg_deep": "#041010",
            "bg_mid": "#0c2a28",
            "glow": "#10b981",
            "accent": "#6ee7b7",
            "subtitle": "#c7ebdd",
            "use_native_crest": False,
        },
        "ash": {
            "bg_deep": "#080a0f",
            "bg_mid": "#1a202b",
            "glow": "#64748b",
            "accent": "#cbd5e1",
            "subtitle": "#b6c2d1",
            "use_native_crest": False,
        },
    }

    def _chapter_parse_rgb(color_val):
        """Парсит hex/Color в кортеж (r, g, b) в диапазоне 0.0..1.0 или None."""
        if not color_val:
            return None
        try:
            c = renpy.color.Color(color_val)
            rgba = c.rgba
            return (float(rgba[0]), float(rgba[1]), float(rgba[2]))
        except Exception:
            return None

    def _chapter_rgb_to_hex(rgb):
        r = max(0, min(255, int(round(rgb[0] * 255.0))))
        g = max(0, min(255, int(round(rgb[1] * 255.0))))
        b = max(0, min(255, int(round(rgb[2] * 255.0))))
        return "#{:02x}{:02x}{:02x}".format(r, g, b)

    def resolve_chapter_theme(bg_color=None, accent_color=None, theme=None):
        """
        Вычисляет полную гармоничную палитру для экрана главы.
        Поддерживает:
          - дефолт ("twilight")
          - именованный пресет theme
          - произвольный bg_color (с автоподбором контрастного bg_deep, accent и glow)
          - произвольный accent_color (с автоподбором glow и подкраской гребня)
        """
        key = theme.strip().lower() if isinstance(theme, str) else "twilight"
        base = CHAPTER_SCREEN_THEMES.get(key, CHAPTER_SCREEN_THEMES["twilight"])

        bg_deep_rgb = _chapter_parse_rgb(base["bg_deep"])
        bg_mid_rgb = _chapter_parse_rgb(base["bg_mid"])
        glow_rgb = _chapter_parse_rgb(base["glow"])
        accent_rgb = _chapter_parse_rgb(base["accent"])
        subtitle_rgb = _chapter_parse_rgb(base["subtitle"])
        use_native_crest = bool(base["use_native_crest"])

        custom_bg = _chapter_parse_rgb(bg_color)
        custom_accent = _chapter_parse_rgb(accent_color)

        if custom_bg is not None:
            use_native_crest = False
            h, s, v = colorsys.rgb_to_hsv(custom_bg[0], custom_bg[1], custom_bg[2])
            # Безопасная яркость фона, чтобы белый заголовок всегда оставался контрастным
            mid_v = max(0.11, min(0.26, v if v >= 0.11 else 0.16))
            mid_s = min(0.78, s)
            deep_v = max(0.035, min(0.10, mid_v * 0.36))
            deep_s = min(1.0, mid_s * 1.08)

            bg_mid_rgb = colorsys.hsv_to_rgb(h, mid_s, mid_v)
            bg_deep_rgb = colorsys.hsv_to_rgb(h, deep_s, deep_v)

            if custom_accent is None:
                if s < 0.10:
                    accent_rgb = (0.82, 0.87, 0.92)
                    glow_rgb = (0.45, 0.54, 0.65)
                    subtitle_rgb = (0.76, 0.81, 0.88)
                else:
                    accent_rgb = colorsys.hsv_to_rgb(h, min(0.42, max(0.24, s * 0.58)), 0.98)
                    glow_rgb = colorsys.hsv_to_rgb(h, min(0.86, max(0.55, s)), 0.88)
                    subtitle_rgb = colorsys.hsv_to_rgb(h, min(0.20, s * 0.30), 0.90)

        if custom_accent is not None:
            use_native_crest = False
            accent_rgb = custom_accent
            ah, a_s, a_v = colorsys.rgb_to_hsv(custom_accent[0], custom_accent[1], custom_accent[2])
            glow_rgb = colorsys.hsv_to_rgb(ah, min(0.92, max(0.48, a_s * 1.25)), max(0.58, min(0.92, a_v * 0.92)))
            subtitle_rgb = colorsys.hsv_to_rgb(ah, min(0.22, a_s * 0.45), 0.90)

        return {
            "bg_deep_rgb": bg_deep_rgb,
            "bg_mid_rgb": bg_mid_rgb,
            "glow_rgb": glow_rgb,
            "accent_rgb": accent_rgb,
            "bg_deep_hex": _chapter_rgb_to_hex(bg_deep_rgb),
            "bg_mid_hex": _chapter_rgb_to_hex(bg_mid_rgb),
            "accent_hex": _chapter_rgb_to_hex(accent_rgb),
            "subtitle_hex": _chapter_rgb_to_hex(subtitle_rgb),
            "use_native_crest": use_native_crest,
        }


## 2. Анимация прорастания ветви (19 кадров) ###################################

image chapter_branch_growth:
    "gui/branch1.png"
    0.22
    "gui/branch2.png"
    0.20
    "gui/branch3.png"
    0.11
    "gui/branch4.png"
    0.11
    "gui/branch5.png"
    0.10
    "gui/branch6.png"
    0.06
    "gui/branch7.png"
    0.06
    "gui/branch8.png"
    0.06
    "gui/branch9.png"
    0.06
    "gui/branch10.png"
    0.06
    "gui/branch11.png"
    0.06
    "gui/branch12.png"
    0.06
    "gui/branch13.png"
    0.06
    "gui/branch14.png"
    0.06
    "gui/branch15.png"
    0.06
    "gui/branch16.png"
    0.10
    "gui/branch17.png"
    0.10
    "gui/branch18.png"
    0.18
    "gui/branch19.png"


## 3. Аппаратные GPU-шейдеры (Живой фон + Живая сумеречная вода) ###############

init 5 python:
    # =========================================================================
    # GPU-шейдер 1: Живой сумеречный фон экрана главы (custom.chapter_backdrop)
    # - Глубокий эллиптический сумеречный градиент с мягким дыханием света
    # - Две тонкие шёлковые световые волны резонанса позади заголовка
    # - Два слоя парящих световых пылинок/искорок
    # - Мягкая кинематографичная виньетка
    # =========================================================================
    renpy.register_shader("custom.chapter_backdrop",
        glsl=100,
        variables="""
            uniform float u_cb_time;
            uniform float u_cb_aspect;
            uniform float u_cb_alpha;
            uniform vec3 u_cb_bg_deep;
            uniform vec3 u_cb_bg_mid;
            uniform vec3 u_cb_glow;
            uniform vec3 u_cb_accent;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float cb_hash21(vec2 p) {
                p = fract(p * vec2(127.1, 311.7));
                p += dot(p, p + 34.23);
                return fract(p.x * p.y);
            }

            vec2 cb_hash22(vec2 p) {
                vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
                p3 += dot(p3, p3.yzx + 33.33);
                return fract((p3.xx + p3.yz) * p3.zy);
            }

            float cb_noise(vec2 p) {
                vec2 i = floor(p);
                vec2 f = fract(p);
                vec2 u = f * f * (3.0 - 2.0 * f);
                float a = cb_hash21(i);
                float b = cb_hash21(i + vec2(1.0, 0.0));
                float c = cb_hash21(i + vec2(0.0, 1.0));
                float d = cb_hash21(i + vec2(1.0, 1.0));
                return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
            }

            float cb_motes(vec2 p, float t, float scale, float speed, float density, float seed_off) {
                vec2 q = p * scale;
                q.y += t * speed * scale;
                q.x -= sin(t * 0.35 + seed_off) * 0.25;

                vec2 cell = floor(q);
                vec2 local = fract(q);
                float accum = 0.0;

                for (int dy = -1; dy <= 1; dy++) {
                    for (int dx = -1; dx <= 1; dx++) {
                        vec2 nb = vec2(float(dx), float(dy));
                        vec2 id = cell + nb;
                        float sp = cb_hash21(id * 1.73 + vec2(seed_off, 5.1));
                        if (sp < density) {
                            vec2 r = cb_hash22(id + vec2(seed_off * 2.1, 13.7));
                            float ph = r.x * 6.28318;
                            vec2 off = vec2(
                                0.18 + 0.64 * r.x + sin(t * (0.6 + r.y * 0.7) + ph) * 0.18,
                                0.18 + 0.64 * r.y + cos(t * (0.45 + r.x * 0.5) + ph) * 0.10
                            );
                            float d = length(nb + off - local);
                            float rad = mix(0.035, 0.085, fract(sp * 23.7));
                            float glow = smoothstep(rad, 0.0, d);
                            float twinkle = 0.35 + 0.65 * (0.5 + 0.5 * sin(t * (1.8 + r.y * 2.2) + ph));
                            accum = max(accum, glow * glow * twinkle);
                        }
                    }
                }
                return accum;
            }
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            vec2 p = vec2(uv.x * u_cb_aspect, uv.y);
            float t = u_cb_time;

            // 1. Эллиптический сумеречный градиент с мягким дыханием света
            vec2 center_d = (uv - vec2(0.5, 0.48)) * vec2(1.05, 1.52);
            float rad = length(center_d);
            float breath = 0.94 + 0.06 * sin(t * 1.15);
            float radial_mix = exp(-rad * rad * 2.35) * breath;

            vec3 col = mix(u_cb_bg_deep, u_cb_bg_mid, clamp(radial_mix * 1.15, 0.0, 1.0));

            // Мягкое центральное свечение за композицией заголовка и гребнем гортензии
            float core_halo = exp(-rad * rad * 5.2) * breath;
            col += u_cb_glow * core_halo * 0.17;

            // 2. Тонкие шёлковые световые волны резонанса (отсылка к Semitone Resonance)
            float horiz_env = smoothstep(0.0, 0.32, uv.x) * smoothstep(1.0, 0.68, uv.x);
            float w1_y = 0.50 + 0.055 * sin(uv.x * 4.4 - t * 0.55) + 0.022 * sin(uv.x * 9.2 + t * 0.35);
            float w2_y = 0.51 - 0.048 * sin(uv.x * 3.7 + t * 0.48 + 1.4) + 0.018 * cos(uv.x * 7.8 - t * 0.40);

            float dy1 = (uv.y - w1_y) / 0.055;
            float dy2 = (uv.y - w2_y) / 0.075;
            float dy3 = (uv.y - w1_y) / 0.0045;
            float ribbon1 = exp(-(dy1 * dy1)) * horiz_env;
            float ribbon2 = exp(-(dy2 * dy2)) * horiz_env;
            float fine_line = exp(-(dy3 * dy3)) * horiz_env * 0.35;

            float wisp_n = cb_noise(vec2(uv.x * 4.5 - t * 0.25, uv.y * 6.0));
            col += u_cb_glow * (ribbon1 * 0.075 + ribbon2 * 0.055) * (0.65 + 0.35 * wisp_n);
            col += u_cb_accent * fine_line * (0.45 + 0.55 * wisp_n) * 0.32;

            // 3. Парящие сумеречные световые пылинки (2 плана глубины)
            float m_far = cb_motes(p, t, 9.5, 0.032, 0.36, 3.1);
            float m_near = cb_motes(p, t, 5.2, 0.055, 0.22, 14.7);
            float mote_zone = smoothstep(0.95, 0.22, rad);
            col += mix(u_cb_accent, vec3(0.96, 0.99, 1.0), 0.35) * (m_far * 0.34 + m_near * 0.46) * (0.35 + 0.65 * mote_zone);

            // 4. Кинематографичная мягкая виньетка по углам
            vec2 vig_v = (uv - vec2(0.5, 0.5)) * vec2(1.18, 1.08);
            float vig = smoothstep(0.46, 1.18, length(vig_v));
            col *= (1.0 - vig * 0.58);

            float a = clamp(u_cb_alpha, 0.0, 1.0);
            gl_FragColor = vec4(clamp(col, 0.0, 1.0) * a, a);
        """
    )

    # =========================================================================
    # GPU-шейдер 2: Живая диагональная водная волна с каустикой (custom.chapter_wave)
    # Накатывает из левого нижнего угла (0, 1) в правый верхний (1, 0):
    # - Domain-warped fBm-турбулентность фронта (никаких плоских синусоид)
    # - Предфронтальное свечение и летящие вперёд световые брызги
    # - Кружевной пенный гребень с яркой акцентной кромкой
    # - Переливающаяся каустика воды в теле волны -> плавный уход в #000000
    # =========================================================================
    renpy.register_shader("custom.chapter_wave",
        glsl=100,
        variables="""
            uniform float u_cw_time;
            uniform float u_cw_progress;
            uniform float u_cw_aspect;
            uniform vec3 u_cw_bg_deep;
            uniform vec3 u_cw_glow;
            uniform vec3 u_cw_accent;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float cw_hash21(vec2 p) {
                p = fract(p * vec2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return fract(p.x * p.y);
            }

            float cw_noise(vec2 p) {
                vec2 i = floor(p);
                vec2 f = fract(p);
                vec2 u = f * f * (3.0 - 2.0 * f);
                float a = cw_hash21(i);
                float b = cw_hash21(i + vec2(1.0, 0.0));
                float c = cw_hash21(i + vec2(0.0, 1.0));
                float d = cw_hash21(i + vec2(1.0, 1.0));
                return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
            }

            float cw_fbm(vec2 p) {
                float val = 0.0;
                float amp = 0.50;
                mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
                for (int i = 0; i < 4; i++) {
                    val += cw_noise(p) * amp;
                    p = rot * p * 2.08 + vec2(9.2, 5.7);
                    amp *= 0.50;
                }
                return val;
            }

            // Процедурная сетка водной каустики (интерференция двух сдвинутых волновых полей)
            float cw_caustic(vec2 p, float t) {
                vec2 q1 = p * 4.4 + vec2(t * 0.55, -t * 0.35);
                vec2 q2 = p * 5.8 + vec2(-t * 0.42, t * 0.60);
                float n1 = cw_noise(q1 + cw_noise(q1 * 1.4));
                float n2 = cw_noise(q2 + cw_noise(q2 * 1.3));
                float r1 = 1.0 - abs(n1 * 2.0 - 1.0);
                float r2 = 1.0 - abs(n2 * 2.0 - 1.0);
                float rr = clamp(r1 * r2, 0.0, 1.0);
                float net = rr * rr * sqrt(rr);
                return clamp(net * 2.6, 0.0, 1.0);
            }
        """,
        fragment_300="""
            // До старта волны кадр полностью прозрачный
            if (u_cw_progress <= 0.001) {
                gl_FragColor = vec4(0.0, 0.0, 0.0, 0.0);
            } else if (u_cw_progress >= 0.999) {
                // По завершении наката — чистый непрозрачный чёрный
                gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0);
            } else {
                vec2 uv = v_tex_coord;
                float t = u_cw_time;

                // Координаты с (0, 0) в левом нижнем углу и (aspect, 1) в правом верхнем
                vec2 p = vec2(uv.x * u_cw_aspect, 1.0 - uv.y);

                // Оси вдоль движения волны и вдоль гребня
                vec2 flow_dir = normalize(vec2(0.82, 0.57));
                vec2 crest_dir = vec2(-flow_dir.y, flow_dir.x);
                float flow = dot(p, flow_dir);
                float along = dot(p, crest_dir);

                // Диагональная позиция пикселя (0 в левом нижнем углу -> 1 в правом верхнем)
                float diag = uv.x * 0.58 + (1.0 - uv.y) * 0.42;

                // Органическая турбулентность фронта (domain-warped fBm + мелкая рябь)
                float warp = cw_fbm(vec2(along * 1.9 - t * 0.35, flow * 1.3 - t * 0.85));
                float surge = cw_fbm(vec2(along * 3.8 + warp * 1.35, t * 0.72));
                float capillary = cw_fbm(vec2(along * 12.0 - t * 1.5, flow * 7.0 - t * 2.4));
                float turb = (surge - 0.5) * 0.145 + (capillary - 0.5) * 0.032;

                // Позиция фронта с безопасным запасом за оба угла экрана
                float front = mix(-0.18, 1.42, u_cw_progress);
                float entry_env = smoothstep(0.0, 0.04, u_cw_progress);

                // d < 0: перед волной | d = 0: гребень | d > 0: тело волны -> чёрный шлейф
                float d = front - (diag + turb);

                // Кружевная структура пены и водных прожилок
                float foam_fbm = cw_fbm(vec2(along * 15.5 + warp * 2.6, d * 22.0 - t * 2.5));
                float foam_ridge = 1.0 - abs(foam_fbm * 2.0 - 1.0);
                float lacy_foam = smoothstep(0.42, 0.88, foam_ridge * 0.72 + capillary * 0.42);

                // 1. Предфронтальное свечение воды и вылетающие вперёд микро-брызги
                float lead_mist = smoothstep(-0.14, 0.015, d) * smoothstep(0.065, -0.005, d);
                float spray_n = cw_noise(vec2(along * 34.0 + warp * 4.0, flow * 28.0 - t * 5.2));
                float spray_band = smoothstep(-0.085, -0.005, d) * smoothstep(0.035, -0.015, d);
                float spray = smoothstep(0.76, 0.94, spray_n) * spray_band;

                // 2. Яркий пенный гребень на передней кромке наката
                float dlip = (d - 0.012) / 0.015;
                float lip_core = exp(-(dlip * dlip));
                float foam_zone = smoothstep(-0.012, 0.020, d) * smoothstep(0.135, 0.025, d);
                float foam_mask = clamp(lip_core * (0.72 + 0.28 * lacy_foam) + foam_zone * lacy_foam * 0.78, 0.0, 1.0);

                // 3. Тело воды: анимированная каустика поверх глубокой сумеречной бездны
                float caustic_env = smoothstep(0.012, 0.075, d) * smoothstep(0.36, 0.085, d);
                float caustic = cw_caustic(vec2(along * 1.15 + warp * 0.45, flow * 1.15 - t * 0.40), t) * caustic_env;

                // Плавный переход тела волны в непрозрачный чистый чёрный (#000000)
                float body_alpha = smoothstep(-0.008, 0.055, d + (foam_fbm - 0.5) * 0.026);
                float abyss_fade = smoothstep(0.055, 0.36, d);

                vec3 water_base = mix(u_cw_bg_deep * 1.45 + u_cw_glow * 0.22, vec3(0.0), abyss_fade);
                vec3 caustic_col = mix(u_cw_glow, u_cw_accent, 0.55) * caustic * 0.82;
                vec3 foam_col = mix(u_cw_accent, vec3(0.96, 0.99, 1.0), clamp(lip_core * 0.75 + lacy_foam * 0.35, 0.0, 1.0));
                vec3 mist_col = mix(u_cw_glow, u_cw_accent, 0.65);

                // Композиция тела волны
                vec3 body_rgb = water_base + caustic_col;
                body_rgb = mix(body_rgb, foam_col, clamp(foam_mask * 0.88, 0.0, 1.0));

                // Световые предфронтальные брызги + дымка перед волной
                float lead_alpha = clamp(lead_mist * 0.24 + spray * 0.75, 0.0, 0.85);
                vec3 lead_rgb = mix(mist_col, vec3(0.95, 0.99, 1.0), spray * 0.75);

                // Собираем premultiplied-результат (тело волны поверх предфронтального ореола)
                vec3 out_premul = lead_rgb * lead_alpha;
                float out_alpha = lead_alpha;

                out_premul = body_rgb * body_alpha + out_premul * (1.0 - body_alpha);
                out_alpha = body_alpha + out_alpha * (1.0 - body_alpha);

                // Лёгкий дополнительный блеск гребня поверх кромки
                out_premul += foam_col * lip_core * 0.22 * (1.0 - abyss_fade);

                out_premul *= entry_env;
                out_alpha *= entry_env;

                gl_FragColor = vec4(clamp(out_premul, 0.0, 1.0), clamp(out_alpha, 0.0, 1.0));
            }
        """
    )


## 4. ATL-контроллеры времени для шейдеров экрана главы ########################

init -1 python:
    def _chapter_calc_wave_progress(elapsed, delay=2.85, duration=1.45):
        if elapsed < delay:
            return 0.0
        raw_p = min(1.0, (elapsed - delay) / max(duration, 0.01))
        # Энергичный кинематографичный разгон наката и мягкое завершение в правом верхнем углу
        smooth_p = raw_p * raw_p * (3.0 - 2.0 * raw_p)
        return min(1.0, 0.72 * smooth_p + 0.28 * raw_p)

    class ChapterBackdropUpdater(object):
        def __init__(self, epoch, fade_in=0.55):
            self.epoch = float(epoch)
            self.fade_in = float(fade_in)

        def __call__(self, trans, st, at):
            if getattr(persistent, "disable_gpu_animations", False):
                trans.u_cb_alpha = 0.0
                return 0.2

            elapsed = max(0.0, _chapter_time.perf_counter() - self.epoch)
            sw = float(config.screen_width)
            sh = float(config.screen_height)
            trans.u_cb_time = elapsed
            trans.u_cb_aspect = sw / max(sh, 1.0)
            trans.u_cb_alpha = min(1.0, elapsed / max(self.fade_in, 0.01))
            return 0

    def chapter_backdrop_func(epoch, fade_in=0.55):
        return ChapterBackdropUpdater(epoch=epoch, fade_in=fade_in)


    class ChapterWaveUpdater(object):
        """
        Управляет накатом живой GPU-волны относительно фиксированного epoch экрана:
        - Не сбрасывается при срабатывании screen timer / взаимодействиях
        - 0.00s..delay: полностью прозрачно
        - delay..(delay + duration): плавный диагональный накат с каустикой и пеной
        - > (delay + duration): удержание чистого чёрного до автозакрытия экрана
        """
        def __init__(self, epoch, delay=2.85, duration=1.45):
            self.epoch = float(epoch)
            self.delay = float(delay)
            self.duration = float(duration)

        def __call__(self, trans, st, at):
            if getattr(persistent, "disable_gpu_animations", False):
                trans.u_cw_progress = 0.0
                return 0.2

            elapsed = max(0.0, _chapter_time.perf_counter() - self.epoch)
            sw = float(config.screen_width)
            sh = float(config.screen_height)
            trans.u_cw_time = elapsed
            trans.u_cw_aspect = sw / max(sh, 1.0)
            trans.u_cw_progress = _chapter_calc_wave_progress(elapsed, self.delay, self.duration)
            return 0

    def chapter_wave_func(epoch, delay=2.85, duration=1.45):
        return ChapterWaveUpdater(epoch=epoch, delay=delay, duration=duration)


## 5. Трансформы каскадного появления элементов ################################

transform chapter_backdrop_gpu_tf(epoch, bg_deep_rgb, bg_mid_rgb, glow_rgb, accent_rgb):
    mesh True
    shader "custom.chapter_backdrop"
    u_cb_time max(0.0, _chapter_time.perf_counter() - epoch)
    u_cb_aspect (float(config.screen_width) / max(float(config.screen_height), 1.0))
    u_cb_alpha min(1.0, max(0.0, _chapter_time.perf_counter() - epoch) / 0.55)
    u_cb_bg_deep bg_deep_rgb
    u_cb_bg_mid bg_mid_rgb
    u_cb_glow glow_rgb
    u_cb_accent accent_rgb
    function chapter_backdrop_func(epoch, 0.55)

transform chapter_wave_gpu_tf(epoch, bg_deep_rgb, glow_rgb, accent_rgb):
    mesh True
    shader "custom.chapter_wave"
    u_cw_time max(0.0, _chapter_time.perf_counter() - epoch)
    u_cw_progress _chapter_calc_wave_progress(max(0.0, _chapter_time.perf_counter() - epoch), 2.85, 1.45)
    u_cw_aspect (float(config.screen_width) / max(float(config.screen_height), 1.0))
    u_cw_bg_deep bg_deep_rgb
    u_cw_glow glow_rgb
    u_cw_accent accent_rgb
    function chapter_wave_func(epoch, 2.85, 1.45)

transform chapter_fade:
    on show:
        alpha 0.0
        easein 0.50 alpha 1.0
    on hide:
        easeout 0.30 alpha 0.0

transform chapter_static_fadeout:
    alpha 0.0
    pause 3.20
    easein 1.10 alpha 1.0

transform chapter_number_appear:
    subpixel True
    alpha 0.0
    yoffset -12
    pause 0.15
    easeout_cubic 0.50 alpha 1.0 yoffset 0

transform chapter_crest_bloom(accent_hex, use_native_crest=True):
    subpixel True
    anchor (0.5, 0.5)
    align (0.5, 0.5)
    alpha 0.0
    zoom 0.84
    matrixcolor (IdentityMatrix() if use_native_crest else (SaturationMatrix(0.0) * TintMatrix(accent_hex)))
    pause 0.28
    easeout_cubic 0.62 alpha 0.96 zoom 1.0

transform chapter_divider_ray(accent_hex, use_native_crest=True, anchor_x=0.0):
    subpixel True
    xanchor anchor_x
    xpos anchor_x
    yalign 0.5
    xzoom 0.0
    alpha 0.0
    matrixcolor (IdentityMatrix() if use_native_crest else (SaturationMatrix(0.0) * TintMatrix(accent_hex)))
    pause 0.32
    parallel:
        easein 0.35 alpha 0.85
    parallel:
        easeout_cubic 0.72 xzoom 1.0

transform chapter_title_appear:
    subpixel True
    alpha 0.0
    yoffset 16
    pause 0.42
    easeout_cubic 0.62 alpha 1.0 yoffset 0

transform chapter_branch_glow_appear(accent_hex):
    subpixel True
    anchor (0.5, 0.5)
    blend "add"
    matrixcolor TintMatrix(accent_hex)
    alpha 0.0
    zoom 1.08
    pause 0.42
    parallel:
        easein 0.45 alpha 0.28
    parallel:
        easeout 2.80 zoom 1.16

transform chapter_branch_static_appear(accent_hex):
    subpixel True
    anchor (0.5, 0.5)
    matrixcolor TintMatrix(accent_hex)
    alpha 0.0
    zoom 1.12
    pause 0.42
    easein 0.50 alpha 0.22

transform chapter_sub_appear:
    subpixel True
    alpha 0.0
    yoffset 10
    pause 0.78
    easeout_cubic 0.55 alpha 1.0 yoffset 0

transform chapter_hint_appear:
    alpha 0.0
    pause 1.65
    easein 0.70 alpha 0.44


## 6. Экран показа главы #######################################################

init -2 python:
    def book_should_skip_chapter_screen():
        return bool(renpy.session.get("_book_skip_next_chapter_screen", False))

    def book_consume_chapter_screen_skip(chapter_text, title_text):
        renpy.session["_book_skip_next_chapter_screen"] = False
        renpy.session["_book_just_skipped_chapter_screen"] = True
        try:
            start_chapter_tracking()
        except Exception:
            pass
        try:
            update_chapter_save_info(chapter_text, title_text)
        except Exception:
            pass

    def book_consume_chapter_pause_skip():
        return bool(renpy.session.pop("_book_just_skipped_chapter_screen", False))

    def book_clear_chapter_screen_skip():
        renpy.session["_book_skip_next_chapter_screen"] = False
        renpy.session["_book_just_skipped_chapter_screen"] = False


screen chapter_screen(
    chapter_text,
    title_text,
    subtitle_text=None,
    bg_color=None,
    accent_color=None,
    theme=None,
    preview_mode=False
):
    modal True
    zorder 200

    default _skip_ch_screen = (not preview_mode) and book_should_skip_chapter_screen()
    default _ch_epoch = _chapter_time.perf_counter()

    if _skip_ch_screen:
        # Запуск главы из Книги Воспоминаний: без показа экрана главы, без звуков и вспышек,
        # но с корректным обновлением трекера главы и метаданных сохранений.
        add Solid("#000000")
        timer 0.001 action [Function(book_consume_chapter_screen_skip, chapter_text, title_text), Hide("chapter_screen", transition=None), Return()]
    else:
        $ _ch_theme = resolve_chapter_theme(bg_color=bg_color, accent_color=accent_color, theme=theme)
        $ _ch_gpu = not getattr(persistent, "disable_gpu_animations", False)

        if not preview_mode:
            on "show" action [Function(start_chapter_tracking), Function(update_chapter_save_info, chapter_text, title_text)]

        # Звуковое сопровождение (синхронизировано с 4.5s ритмом и накатом волны)
        timer 0.0625 action Play("ui_sfx", "audio/sfx/next-chapter.opus")
        timer 1.25 action Play("ui_sfx1", "audio/sfx/wave-splash.opus")

        # Автоматическое завершение после полного укрытия экрана волной (#000000)
        if preview_mode:
            timer 4.50 action [Stop("ui_sfx1", fadeout=0.2), Hide("chapter_screen", transition=Dissolve(0.35))]
        else:
            timer 4.50 action [Hide("chapter_screen", transition=None), Return()]

        # Мгновенный пропуск кликом или клавишами
        $ _skip_action = ([Stop("ui_sfx1", fadeout=0.2), Hide("chapter_screen", transition=Dissolve(0.3))] if preview_mode else [Stop("ui_sfx1", fadeout=0.2), Hide("chapter_screen", transition=Dissolve(0.3)), Return()])
        key "dismiss" action _skip_action
        key "button_select" action _skip_action
        if preview_mode:
            key "game_menu" action _skip_action

        # Полноэкранная невидимая кнопка для пропуска кликом
        button:
            style "empty"
            mouse "default"
            xfill True
            yfill True
            action _skip_action

        # --------------------------------------------------------------------------
        # СЛОЙ 1: Живой сумеречный GPU-фон (или чистый статичный фолбэк)
        # --------------------------------------------------------------------------
        if _ch_gpu:
            add Solid("#ffffff") id "ch_backdrop_gpu":
                xsize config.screen_width
                ysize config.screen_height
                at chapter_backdrop_gpu_tf(
                    _ch_epoch,
                    _ch_theme["bg_deep_rgb"],
                    _ch_theme["bg_mid_rgb"],
                    _ch_theme["glow_rgb"],
                    _ch_theme["accent_rgb"]
                )
        else:
            frame id "ch_backdrop_static":
                style "empty"
                xfill True
                yfill True
                background Solid(_ch_theme["bg_deep_hex"])
                at chapter_fade
            add "gui/main_menu/vignette.png" id "ch_vignette_static":
                alpha 0.45
                at chapter_fade

        # --------------------------------------------------------------------------
        # СЛОЙ 2 и 3: Открытая сумеречная композиция (ветвь позади + типографика)
        # --------------------------------------------------------------------------
        fixed:
            align (0.5, 0.5)
            xsize 1440
            ysize 680

            # Деликатный световой силуэт растущей ветви позади заголовка
            if _ch_gpu:
                add "chapter_branch_growth" id "ch_branch":
                    xpos 0.5
                    ypos 0.5
                    xoffset 290
                    yoffset -40
                    at chapter_branch_glow_appear(_ch_theme["accent_hex"])
            else:
                add "gui/branch19.png" id "ch_branch":
                    xpos 0.5
                    ypos 0.5
                    xoffset 290
                    yoffset -40
                    at chapter_branch_static_appear(_ch_theme["accent_hex"])

            # Центрированный текстовый блок в стиле «Сумеречной гортензии»
            vbox:
                align (0.5, 0.5)
                spacing 16
                xmaximum 1320

                # Номер главы / эпилог тома
                text chapter_text id "ch_number":
                    style "chapter_number_style"
                    color _ch_theme["accent_hex"]
                    at chapter_number_appear

                # Симметричный расходящийся разделитель с центральным гребнем гортензии
                hbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 18

                    fixed:
                        xsize 270
                        ysize 3
                        yalign 0.5
                        add "gui/theme/divider_line.png" id "ch_ray_left":
                            xsize 270
                            ysize 3
                            at chapter_divider_ray(_ch_theme["accent_hex"], _ch_theme["use_native_crest"], 1.0)

                    fixed:
                        xsize 220
                        ysize 64
                        yalign 0.5
                        add "gui/theme/hydrangea_divider_crest.png" id "ch_crest":
                            ysize 62
                            fit "contain"
                            at chapter_crest_bloom(_ch_theme["accent_hex"], _ch_theme["use_native_crest"])

                    fixed:
                        xsize 270
                        ysize 3
                        yalign 0.5
                        add "gui/theme/divider_line.png" id "ch_ray_right":
                            xsize 270
                            ysize 3
                            at chapter_divider_ray(_ch_theme["accent_hex"], _ch_theme["use_native_crest"], 0.0)

                # Главный заголовок главы (Philosopher-Bold)
                text title_text id "ch_title":
                    style "chapter_title_style"
                    at chapter_title_appear

                # Опциональный подзаголовок (акты главы 4.5 и т.п.)
                if subtitle_text:
                    text subtitle_text id "ch_subtitle":
                        style "chapter_subtitle_style"
                        color _ch_theme["subtitle_hex"]
                        at chapter_sub_appear

        # --------------------------------------------------------------------------
        # СЛОЙ 4: Ненавязчивая подсказка пропуска (уходит под волну в финале)
        # --------------------------------------------------------------------------
        text _("Нажмите в любое место для продолжения") id "ch_hint":
            style "chapter_skip_hint"
            at chapter_hint_appear

        # --------------------------------------------------------------------------
        # СЛОЙ 5: Живая диагональная водная GPU-волна с каустикой (или fadeout)
        # --------------------------------------------------------------------------
        if _ch_gpu:
            add Solid("#ffffff") id "ch_wave_gpu":
                xsize config.screen_width
                ysize config.screen_height
                at chapter_wave_gpu_tf(
                    _ch_epoch,
                    _ch_theme["bg_deep_rgb"],
                    _ch_theme["glow_rgb"],
                    _ch_theme["accent_rgb"]
                )
        else:
            add Solid("#000000") id "ch_wave_static":
                xsize config.screen_width
                ysize config.screen_height
                at chapter_static_fadeout


## 7. Стили оформления текста («Сумеречная гортензия») #########################

style chapter_number_style is default:
    color UI_ACCENT_ICE
    font UI_FONT_SEMIBOLD
    size 26
    kerning 4.5
    xalign 0.5
    text_align 0.5
    outlines [ (1, "#050b18dd", 0, 1) ]

style chapter_title_style is default:
    color UI_TEXT_PRIMARY
    font UI_FONT_DISPLAY_BOLD
    size 66
    xalign 0.5
    text_align 0.5
    layout "subtitle"
    xmaximum 1320
    line_spacing 6
    outlines [ (2, "#040a16ee", 0, 2), (1, "#74b1fd28", 0, 0) ]

style chapter_subtitle_style is default:
    color UI_TEXT_SECONDARY
    font UI_FONT_DISPLAY
    size 29
    xalign 0.5
    text_align 0.5
    italic True
    layout "subtitle"
    xmaximum 1160
    top_margin 4
    outlines [ (1, "#040a16cc", 0, 1) ]

style chapter_skip_hint is default:
    color UI_TEXT_MUTED
    font UI_FONT_MEDIUM
    size 16
    kerning 1.2
    xalign 0.5
    yalign 0.945
    outlines [ (1, "#040a16aa", 0, 1) ]
