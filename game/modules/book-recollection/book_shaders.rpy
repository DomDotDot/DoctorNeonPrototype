################################################################################
## Модуль «Книга Воспоминаний» — Аппаратные GPU-шейдеры и Displayables
## Semitone Resonance
##
## 5 GLSL-шейдеров (glsl=100, mesh True) с фолбэком под disable_gpu_animations:
##   1. custom.library_atmosphere — живое дыхание лампы и золотистые пылинки
##   2. custom.book_paper_surface — пергамент + normal map + тень корешка + рваный край
##   3. custom.book_cover_3d      — перспективное 3D-раскрытие / закрытие обложки
##   4. custom.book_page_turn     — 3D-цилиндрический перегиб перелистываемой страницы
##   5. custom.book_focus_blur    — зум в вклеенное фото + радиальный боке-блюр -> чёрный
################################################################################

init -10 python:
    import math
    import time as _book_time

    # ==========================================================================
    # 1. Живая атмосфера библиотеки (пылинки, тёплая лампа, виньетка)
    # ==========================================================================
    renpy.register_shader("custom.library_atmosphere",
        glsl=100,
        variables="""
            uniform float u_la_time;
            uniform float u_la_aspect;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_functions="""
            float la_hash21(vec2 p) {
                p = fract(p * vec2(127.1, 311.7));
                p += dot(p, p + 34.23);
                return fract(p.x * p.y);
            }

            vec2 la_hash22(vec2 p) {
                vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
                p3 += dot(p3, p3.yzx + 33.33);
                return fract((p3.xx + p3.yz) * p3.zy);
            }

            float la_motes(vec2 p, float t, float scale, float speed, float density, float seed_off) {
                vec2 q = p * scale;
                q.y += t * speed * scale;
                q.x += sin(t * 0.28 + seed_off + q.y * 0.35) * 0.16;

                vec2 cell = floor(q);
                vec2 local = fract(q);
                float accum = 0.0;

                for (int dy = -1; dy <= 1; dy++) {
                    for (int dx = -1; dx <= 1; dx++) {
                        vec2 nb = vec2(float(dx), float(dy));
                        vec2 id = cell + nb;
                        float sp = la_hash21(id * 1.91 + vec2(seed_off, 7.3));
                        if (sp < density) {
                            vec2 r = la_hash22(id + vec2(seed_off * 1.7, 11.4));
                            float ph = r.x * 6.28318;
                            vec2 off = vec2(
                                0.18 + 0.64 * r.x + sin(t * (0.45 + r.y * 0.55) + ph) * 0.14,
                                0.18 + 0.64 * r.y + cos(t * (0.35 + r.x * 0.45) + ph) * 0.10
                            );
                            float d = length(nb + off - local);
                            float rad = mix(0.032, 0.088, fract(sp * 19.3));
                            float glow = smoothstep(rad, 0.0, d);
                            float twinkle = 0.32 + 0.68 * (0.5 + 0.5 * sin(t * (1.5 + r.y * 2.0) + ph));
                            accum = max(accum, glow * glow * twinkle);
                        }
                    }
                }
                return accum;
            }
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            vec2 p = vec2(uv.x * u_la_aspect, uv.y);
            float t = u_la_time;

            // Мягкое тёплое дыхание настольного фонаря и верхнего купольного света
            float lamp_flicker = 0.90 + 0.06 * sin(t * 2.3) + 0.04 * sin(t * 5.7 + 1.1);
            vec2 lamp_d = (uv - vec2(0.66, 0.56)) * vec2(u_la_aspect, 1.0);
            float lamp_glow = exp(-dot(lamp_d, lamp_d) * 7.5) * lamp_flicker;

            vec2 dome_d = (uv - vec2(0.52, 0.12)) * vec2(u_la_aspect * 0.72, 1.0);
            float dome_glow = exp(-dot(dome_d, dome_d) * 2.8) * (0.94 + 0.06 * sin(t * 0.8));

            // Золотистые парящие пылинки (2 слоя глубины)
            float m_far = la_motes(p, t, 8.5, 0.024, 0.34, 2.7);
            float m_near = la_motes(p, t, 4.6, 0.044, 0.22, 13.9);
            float motes = m_far * 0.48 + m_near * 0.72;

            // Тёплая кинематографичная виньетка по краям экрана
            vec2 vig_d = (uv - vec2(0.5, 0.5)) * vec2(1.12, 1.08);
            float vig = smoothstep(0.42, 1.12, length(vig_d));

            vec3 warm_gold = vec3(1.0, 0.86, 0.56);
            vec3 amber_glow = vec3(1.0, 0.74, 0.36);
            vec3 dark_tint = vec3(0.05, 0.03, 0.06);

            // Сборка premultiplied alpha: виньетка затемняет, свет и пылинки мягко подсвечивают
            float dark_a = vig * 0.48;
            vec3 add_col = amber_glow * lamp_glow * 0.22
                         + warm_gold * dome_glow * 0.12
                         + mix(warm_gold, vec3(1.0, 0.97, 0.88), 0.45) * motes * 0.62;
            float add_a = clamp(lamp_glow * 0.14 + dome_glow * 0.08 + motes * 0.45, 0.0, 0.65);

            float out_a = clamp(dark_a + add_a * (1.0 - dark_a * 0.35), 0.0, 0.85);
            vec3 out_rgb = dark_tint * dark_a + add_col;
            gl_FragColor = vec4(clamp(out_rgb, 0.0, 1.0), out_a);
        """
    )

    # ==========================================================================
    # 2. Пергаментная страница книги с картой нормалей и тенью сгиба
    #    tex0 = parchment_albedo.png
    #    tex1 = parchment_normal.png (tangent-space normal map)
    #    tex2 = parchment_edge_mask.png (органическая маска рваного края)
    # ==========================================================================
    renpy.register_shader("custom.book_paper_surface",
        glsl=100,
        variables="""
            uniform float u_lod_bias;
            uniform sampler2D tex0;
            uniform sampler2D tex1;
            uniform sampler2D tex2;
            uniform float u_bp_side;
            uniform float u_bp_time;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord.xy;
            float is_right = step(0.5, u_bp_side);

            // Маска края зеркалится для правой страницы (корешок всегда ровный)
            vec2 mask_uv = vec2(mix(uv.x, 1.0 - uv.x, is_right), uv.y);
            float edge_mask = texture2D(tex2, mask_uv, u_lod_bias).r;

            if (edge_mask <= 0.01) {
                gl_FragColor = vec4(0.0);
            } else {
                // Поворачиваем UV правой страницы на 180°, чтобы левая и правая страницы не повторялись зеркально и не имели швов
                vec2 tex_uv = (is_right > 0.5) ? vec2(1.0 - uv.x, 1.0 - uv.y) : uv;

                vec3 albedo = texture2D(tex0, tex_uv, u_lod_bias).rgb;
                vec3 n_map = texture2D(tex1, tex_uv, u_lod_bias).rgb * 2.0 - 1.0;

                // Расстояние от корешка (0.0 = сгиб в центре книги, 1.0 = внешний край)
                float spine_dist = mix(1.0 - uv.x, uv.x, is_right);

                // Физическая 3D-кривизна страницы (плавный прогиб в корешок + лёгкий купол листа)
                float side_sign = mix(1.0, -1.0, is_right);
                float spine_slope = exp(-spine_dist * 10.5) * 0.78 * side_sign;
                float page_arch = (spine_dist - 0.55) * 0.14 * (-side_sign);

                vec3 page_n = normalize(vec3(
                    n_map.x * 0.42 + spine_slope + page_arch,
                    n_map.y * 0.42,
                    max(0.25, n_map.z)
                ));

                // Тёплый направленный свет от настольной лампы сверху-справа
                float warm_breath = 0.985 + 0.015 * sin(u_bp_time * 1.8);
                vec3 light_dir = normalize(vec3(0.26, -0.34, 0.90));
                float ndl = clamp(dot(page_n, light_dir), 0.0, 1.0);
                float lighting = (0.76 + 0.29 * ndl) * warm_breath;

                // Глубокая мягкая тень в сгибе корешка (gutter shadow)
                float gutter = 1.0 - 0.40 * exp(-spine_dist * 11.5);
                float crease_line = 1.0 - 0.26 * exp(-spine_dist * 55.0);

                // Винтажное деликатное подтемнение к внешним краям страницы
                float outer_edge = smoothstep(0.78, 1.0, spine_dist);
                float v_edge = smoothstep(0.36, 0.50, abs(uv.y - 0.5));
                float age_border = 1.0 - (outer_edge * 0.11 + v_edge * 0.08);

                // Тёплое усиление волокон на кромке рваного края
                float rim_darken = mix(0.78, 1.0, smoothstep(0.10, 0.85, edge_mask));

                vec3 col = albedo * lighting * gutter * crease_line * age_border * rim_darken;
                // Лёгкий тёплый оттенок лампы на выпуклой части листа
                float warm_hi = smoothstep(0.18, 0.55, spine_dist) * (1.0 - smoothstep(0.60, 0.98, spine_dist));
                col += vec3(0.032, 0.022, 0.008) * warm_hi * warm_breath;

                col = clamp(col, 0.0, 1.0);
                gl_FragColor = vec4(col * edge_mask, edge_mask);
            }
        """
    )

    # ==========================================================================
    # 3. Перспективное 3D-открытие / закрытие кожаной обложки вокруг корешка
    #    tex0 = cover_leather_front.png
    #    tex1 = parchment_albedo.png (внутренняя сторона раскрытой левой страницы)
    #    tex2 = parchment_normal.png
    #    u_bc_progress: 0.0 (закрыта справа) -> 1.0 (открыта слева)
    # ==========================================================================
    renpy.register_shader("custom.book_cover_3d",
        glsl=100,
        variables="""
            uniform float u_lod_bias;
            uniform sampler2D tex0;
            uniform sampler2D tex1;
            uniform sampler2D tex2;
            uniform float u_bc_progress;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord.xy;
            float p = clamp(u_bc_progress, 0.0, 1.0);

            // Плавный кинематографический ход с ощущением веса переплёта
            float ease = p * p * (3.0 - 2.0 * p);
            float theta = ease * 3.14159265;
            float c = cos(theta);
            float s = sin(theta);

            // Корешок строго по центру X = 0.5; обложка занимает половину ширины (0.465)
            float half_w = 0.465;
            float edge_x = 0.5 + half_w * c;

            // Внешняя падающая тень на правую или левую половину разворота под поднимающейся обложкой
            float shadow_a = 0.0;
            if (uv.x >= 0.5 && uv.x <= 0.5 + half_w && uv.y >= 0.03 && uv.y <= 0.97) {
                float d_right = (uv.x - max(0.5, edge_x)) / max(half_w, 0.001);
                if (d_right > 0.0) {
                    shadow_a = exp(-d_right * (3.2 + 2.5 * p)) * s * 0.52;
                }
            }

            bool on_front = (c >= 0.0);
            float min_x = on_front ? 0.5 : edge_x;
            float max_x = on_front ? edge_x : 0.5;
            float span = max(abs(edge_x - 0.5), 0.004);

            if (uv.x >= min_x && uv.x <= max_x) {
                // Нормализованная координата u_local: 0.0 у корешка -> 1.0 у внешнего края обложки
                float u_local = on_front
                    ? (uv.x - 0.5) / span
                    : (0.5 - uv.x) / span;

                // Перспективное расширение по Y при поднятии внешнего края к камере
                float persp = 1.0 + 0.115 * s * u_local;
                float v_local = (uv.y - 0.5) / persp + 0.5;

                // Отступ обложки по вертикали (3%..97%)
                float v_norm = (v_local - 0.025) / 0.95;

                if (v_norm >= 0.0 && v_norm <= 1.0) {
                    vec3 col;
                    if (on_front) {
                        // Лицевая кожаная обложка с тиснёной лавандой
                        vec2 cov_uv = vec2(clamp(u_local, 0.0, 1.0), clamp(v_norm, 0.0, 1.0));
                        col = texture2D(tex0, cov_uv, u_lod_bias).rgb;

                        // Динамическое освещение поворачивающейся плоскости обложки
                        vec3 n_plane = normalize(vec3(s, 0.0, max(0.05, c)));
                        vec3 l_dir = normalize(vec3(0.32, -0.28, 0.90));
                        float ndl = clamp(dot(n_plane, l_dir), 0.0, 1.0);
                        float spec = pow(max(clamp(dot(reflect(-l_dir, n_plane), vec3(0.0, 0.0, 1.0)), 0.0, 1.0), 0.0001), 14.0);
                        col = col * (0.52 + 0.58 * ndl) + vec3(0.24, 0.18, 0.12) * spec * s;
                    } else {
                        // Обратная сторона обложки (раскрывающийся форзац + левый пергаментный лист)
                        vec2 pg_uv = vec2(clamp(1.0 - u_local, 0.0, 1.0), clamp(v_norm, 0.0, 1.0));
                        vec3 paper = texture2D(tex1, pg_uv, u_lod_bias).rgb;
                        vec3 n_tex = texture2D(tex2, pg_uv, u_lod_bias).rgb * 2.0 - 1.0;

                        // Тонкая фиолетовая кромка кожаного переплёта по внешним краям
                        float border_frame = step(0.028, pg_uv.x) * step(0.025, pg_uv.y) * step(pg_uv.y, 0.975);
                        vec3 leather_rim = vec3(0.29, 0.21, 0.34);

                        vec3 n_plane = normalize(vec3(-s + n_tex.x * 0.25, n_tex.y * 0.25, max(0.08, -c)));
                        vec3 l_dir = normalize(vec3(0.26, -0.34, 0.90));
                        float ndl = clamp(dot(n_plane, l_dir), 0.0, 1.0);
                        float gutter = 1.0 - 0.36 * exp(-(1.0 - pg_uv.x) * 10.0);

                        vec3 lit_paper = paper * (0.64 + 0.42 * ndl) * gutter;
                        col = mix(leather_rim * (0.6 + 0.4 * ndl), lit_paper, border_frame);
                    }

                    // Мягкое антиалиасирование краёв 3D-полигона
                    float aa_x = smoothstep(0.0, 0.015, u_local) * smoothstep(1.0, 0.985, u_local);
                    float aa_y = smoothstep(0.0, 0.012, v_norm) * smoothstep(1.0, 0.988, v_norm);
                    float a = clamp(aa_x * aa_y, 0.0, 1.0);
                    // В самом корешке стык остаётся плотным
                    if (u_local < 0.04) {
                        a = clamp(aa_y, 0.0, 1.0);
                    }
                    gl_FragColor = vec4(clamp(col, 0.0, 1.0) * a, a);
                } else {
                    gl_FragColor = vec4(0.0, 0.0, 0.0, shadow_a);
                }
            } else {
                // Только падающая тень на открывающуюся правую половину
                gl_FragColor = vec4(0.02 * shadow_a, 0.01 * shadow_a, 0.02 * shadow_a, shadow_a);
            }
        """
    )

    # ==========================================================================
    # 4. 3D-цилиндрическое перелистывание страницы (Page Curl + Normal Shading)
    #    tex0 = parchment_albedo.png
    #    tex1 = parchment_normal.png
    #    u_pt_progress: 0.0 -> 1.0
    #    u_pt_dir: +1.0 (вперёд: справа налево), -1.0 (назад: слева направо)
    # ==========================================================================
    renpy.register_shader("custom.book_page_turn",
        glsl=100,
        variables="""
            uniform float u_lod_bias;
            uniform sampler2D tex0;
            uniform sampler2D tex1;
            uniform float u_pt_progress;
            uniform float u_pt_dir;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord.xy;
            float p = clamp(u_pt_progress, 0.0, 1.0);

            if (p <= 0.002 || p >= 0.998) {
                gl_FragColor = vec4(0.0);
            } else {
                // Отражаем X для обратного перелистывания (слева направо)
                float x = (u_pt_dir >= 0.0) ? uv.x : (1.0 - uv.x);
                float y = uv.y;

                float ease = p * p * (3.0 - 2.0 * p);
                float theta = ease * 3.14159265;
                float c = cos(theta);
                float s = sin(theta);

                // Корешок по центру x = 0.5, край листа движется от 0.985 к 0.015
                // С небольшим естественным косым запаздыванием верхнего края (как при захвате пальцем снизу)
                float skew = (0.5 - y) * 0.045 * s;
                float edge_x = clamp(0.5 + 0.485 * c + skew, 0.012, 0.988);

                float min_x = min(0.5, edge_x);
                float max_x = max(0.5, edge_x);
                float span = max(abs(edge_x - 0.5), 0.005);

                // Динамическая падающая тень на нижний разворот позади движущегося сгиба
                float under_shadow = 0.0;
                float dist_after = (edge_x >= 0.5) ? (x - max_x) : (min_x - x);
                if (dist_after > 0.0 && dist_after < 0.24) {
                    under_shadow = exp(-dist_after * 16.0) * s * 0.46;
                }
                // Также мягкая тень в корешке во время подъёма листа
                float spine_shadow = exp(-abs(x - 0.5) * 14.0) * s * 0.24;
                float total_sh = clamp(under_shadow + spine_shadow, 0.0, 0.55);

                if (x >= min_x && x <= max_x) {
                    float u_loc = (edge_x >= 0.5) ? (x - 0.5) / span : (0.5 - x) / span;

                    // Перспективная дуга подъёма перелистываемого листа
                    float arch = sin(u_loc * 1.570796) * s;
                    float persp = 1.0 + 0.075 * arch;
                    float v_loc = (y - 0.5) / persp + 0.5;

                    if (v_loc >= 0.0 && v_loc <= 1.0) {
                        vec2 pg_uv = vec2(clamp(u_loc, 0.0, 1.0), clamp(v_loc, 0.0, 1.0));
                        vec3 paper = texture2D(tex0, pg_uv, u_lod_bias).rgb;
                        vec3 n_tex = texture2D(tex1, pg_uv, u_lod_bias).rgb * 2.0 - 1.0;

                        // Цилиндрическая нормаль загиба + микрорельеф бумаги
                        float curl_slope = cos(u_loc * 2.35) * s * 0.92;
                        vec3 n_page = normalize(vec3(
                            curl_slope + n_tex.x * 0.35,
                            n_tex.y * 0.35,
                            max(0.18, abs(c) * 0.65 + 0.35)
                        ));
                        vec3 l_dir = normalize(vec3(0.30, -0.32, 0.89));
                        float ndl = clamp(dot(n_page, l_dir), 0.0, 1.0);

                        // Тёплый блик на гребне изгиба и затенение с обратной стороны
                        float crest_hi = pow(max(clamp(sin(u_loc * 3.14159) * s, 0.0, 1.0), 0.0001), 1.6) * 0.16;
                        float back_dim = (edge_x >= 0.5) ? 1.0 : 0.94;
                        float gutter = 1.0 - 0.34 * exp(-u_loc * 10.0);

                        vec3 col = paper * (0.68 + 0.38 * ndl) * back_dim * gutter + vec3(0.08, 0.06, 0.03) * crest_hi;

                        // Край перелистываемого листа имеет мягкий тёмный бумажный торец
                        float edge_rim = 1.0 - 0.25 * smoothstep(0.95, 1.0, u_loc);
                        col *= edge_rim;

                        // Плавное появление в начале (0..0.06) и укладка в конце (0.94..1.0)
                        float env = smoothstep(0.0, 0.07, p) * smoothstep(1.0, 0.93, p);
                        float aa_y = smoothstep(0.0, 0.015, v_loc) * smoothstep(1.0, 0.985, v_loc);
                        float a = clamp(env * aa_y, 0.0, 1.0);

                        gl_FragColor = vec4(clamp(col, 0.0, 1.0) * a, a);
                    } else {
                        gl_FragColor = vec4(0.02 * total_sh, 0.01 * total_sh, 0.01 * total_sh, total_sh);
                    }
                } else {
                    gl_FragColor = vec4(0.02 * total_sh, 0.01 * total_sh, 0.01 * total_sh, total_sh);
                }
            }
        """
    )

    # ==========================================================================
    # 5. Кинематографический зум в вклеенное фото + GPU боке-блюр + dissolve в чёрный
    # ==========================================================================
    renpy.register_shader("custom.book_focus_blur",
        glsl=100,
        variables="""
            uniform float u_lod_bias;
            uniform sampler2D tex0;
            uniform float u_fb_progress;
            uniform vec2 u_fb_focus;
            uniform float u_fb_aspect;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord.xy;
            float p = clamp(u_fb_progress, 0.0, 1.0);

            // Ускоряющийся зум прямо в центр вклеенной фотографии на правой странице
            float ease = p * p * (3.0 - 2.0 * p);
            float zoom = mix(1.0, 2.40, ease * (0.45 + 0.55 * ease));
            vec2 zuv = u_fb_focus + (uv - u_fb_focus) / zoom;

            // Мягкий 12-точечный дисковый боке-блюр с учётом aspect ratio
            float blur_rad = 0.024 * smoothstep(0.06, 0.88, p);
            vec2 rad_vec = vec2(blur_rad / max(u_fb_aspect, 0.5), blur_rad);

            vec4 acc = texture2D(tex0, clamp(zuv, 0.001, 0.999), u_lod_bias) * 0.22;

            // Кольцо 1 (6 сэмплов) + Кольцо 2 (6 сэмплов со сдвигом угла)
            for (int i = 0; i < 6; i++) {
                float a1 = float(i) * 1.04719755;
                float a2 = a1 + 0.52359877;
                vec2 o1 = vec2(cos(a1), sin(a1)) * rad_vec * 0.52;
                vec2 o2 = vec2(cos(a2), sin(a2)) * rad_vec;
                acc += texture2D(tex0, clamp(zuv + o1, 0.001, 0.999), u_lod_bias) * 0.075;
                acc += texture2D(tex0, clamp(zuv + o2, 0.001, 0.999), u_lod_bias) * 0.055;
            }

            // Плавный dissolve в глубокий чёрный к моменту запуска главы / флешбека / CG
            float fade_black = smoothstep(0.30, 0.97, p);
            vec3 final_rgb = acc.rgb * (1.0 - fade_black);

            gl_FragColor = vec4(final_rgb, 1.0);
        """
    )


init -5 python:
    # ==========================================================================
    # Python Displayables для аппаратных шейдеров (с фолбэком под disable_gpu_animations)
    # ==========================================================================

    class LibraryAtmosphereDisplayable(renpy.Displayable):
        def __init__(self, **properties):
            super(LibraryAtmosphereDisplayable, self).__init__(**properties)
            self._solid = Solid("#ffffff")

        def render(self, width, height, st, at):
            if getattr(persistent, "disable_gpu_animations", False):
                return renpy.display.render.Render(width, height)
            surf = renpy.display.render.render(self._solid, width, height, st, at)
            rv = renpy.display.render.Render(width, height)
            rv.mesh = True
            rv.add_shader("custom.library_atmosphere")
            rv.add_uniform("u_la_time", float(at))
            rv.add_uniform("u_la_aspect", float(width) / max(float(height), 1.0))
            rv.blit(surf, (0, 0))
            renpy.display.render.redraw(self, 0)
            return rv

        def visit(self):
            return [self._solid]


    class BookPaperSurfaceDisplayable(renpy.Displayable):
        """
        Рендерит одну пергаментную страницу книги (side=0 левая, side=1 правая)
        через GLSL-шейдер с текстурой бумаги, картой нормалей и маской рваного края.
        """
        def __init__(self, side=0, xsize=628, ysize=816, **properties):
            super(BookPaperSurfaceDisplayable, self).__init__(**properties)
            self.side = int(side)
            self.xsize = int(xsize)
            self.ysize = int(ysize)
            self._albedo = Transform("gui/book/parchment_albedo.avif", xysize=(self.xsize, self.ysize))
            self._normal = Transform("gui/book/parchment_normal.avif", xysize=(self.xsize, self.ysize))
            self._mask = Transform("gui/book/parchment_edge_mask.avif", xysize=(self.xsize, self.ysize))

        def render(self, width, height, st, at):
            w, h = self.xsize, self.ysize
            r_alb = renpy.display.render.render(self._albedo, w, h, st, at)

            if getattr(persistent, "disable_gpu_animations", False):
                rv = renpy.display.render.Render(w, h)
                rv.blit(r_alb, (0, 0))
                return rv

            r_nrm = renpy.display.render.render(self._normal, w, h, st, at)
            r_msk = renpy.display.render.render(self._mask, w, h, st, at)

            rv = renpy.display.render.Render(w, h)
            rv.mesh = True
            rv.add_shader("custom.book_paper_surface")
            rv.add_uniform("u_bp_side", float(self.side))
            rv.add_uniform("u_bp_time", float(at))
            rv.blit(r_alb, (0, 0))
            rv.blit(r_nrm, (0, 0))
            rv.blit(r_msk, (0, 0))
            renpy.display.render.redraw(self, 0.05)
            return rv

        def visit(self):
            return [self._albedo, self._normal, self._mask]


    class BookCover3DDisplayable(renpy.Displayable):
        """
        GPU-анимация 3D-открытия (reverse=False) или закрытия (reverse=True) кожаной обложки.
        """
        def __init__(self, duration=0.85, reverse=False, epoch=0.0, xsize=1380, ysize=880, **properties):
            super(BookCover3DDisplayable, self).__init__(**properties)
            self.duration = max(0.05, float(duration))
            self.reverse = bool(reverse)
            self.epoch = float(epoch)
            self.xsize = int(xsize)
            self.ysize = int(ysize)
            self._cover = Transform("gui/book/cover_leather_front.avif", xysize=(self.xsize, self.ysize))
            self._paper = Transform("gui/book/parchment_albedo.avif", xysize=(self.xsize, self.ysize))
            self._normal = Transform("gui/book/parchment_normal.avif", xysize=(self.xsize, self.ysize))

        def render(self, width, height, st, at):
            w, h = self.xsize, self.ysize
            elapsed = max(0.0, _book_time.perf_counter() - self.epoch) if self.epoch > 0.0 else float(st)
            raw_p = min(1.0, elapsed / self.duration)
            prog = (1.0 - raw_p) if self.reverse else raw_p

            if getattr(persistent, "disable_gpu_animations", False):
                # Мягкий 2D-фолбэк без GLSL-шейдера
                alpha = (1.0 - prog) if not self.reverse else prog
                r_cov = renpy.display.render.render(
                    Transform("gui/book/cover_leather_front.avif", xysize=(640, 854), alpha=alpha),
                    w, h, st, at
                )
                rv = renpy.display.render.Render(w, h)
                rv.blit(r_cov, (w // 2, 13))
                if raw_p < 1.0:
                    renpy.display.render.redraw(self, 0)
                return rv

            r_cov = renpy.display.render.render(self._cover, w, h, st, at)
            r_pap = renpy.display.render.render(self._paper, w, h, st, at)
            r_nrm = renpy.display.render.render(self._normal, w, h, st, at)

            rv = renpy.display.render.Render(w, h)
            rv.mesh = True
            rv.add_shader("custom.book_cover_3d")
            rv.add_uniform("u_bc_progress", float(prog))
            rv.blit(r_cov, (0, 0))
            rv.blit(r_pap, (0, 0))
            rv.blit(r_nrm, (0, 0))
            if raw_p < 1.0:
                renpy.display.render.redraw(self, 0)
            return rv

        def visit(self):
            return [self._cover, self._paper, self._normal]


    class BookPageTurnDisplayable(renpy.Displayable):
        """
        GPU-анимация 3D-перелистывания страницы поверх открытого разворота.
        direction=+1 (вперёд: справа налево), direction=-1 (назад: слева направо).
        """
        def __init__(self, duration=0.52, direction=1, epoch=0.0, xsize=1276, ysize=816, **properties):
            super(BookPageTurnDisplayable, self).__init__(**properties)
            self.duration = max(0.05, float(duration))
            self.direction = 1.0 if direction >= 0 else -1.0
            self.epoch = float(epoch)
            self.xsize = int(xsize)
            self.ysize = int(ysize)
            self._paper = Transform("gui/book/parchment_albedo.avif", xysize=(self.xsize, self.ysize))
            self._normal = Transform("gui/book/parchment_normal.avif", xysize=(self.xsize, self.ysize))

        def render(self, width, height, st, at):
            w, h = self.xsize, self.ysize
            elapsed = max(0.0, _book_time.perf_counter() - self.epoch) if self.epoch > 0.0 else float(st)
            raw_p = min(1.0, elapsed / self.duration)

            if raw_p >= 1.0 or getattr(persistent, "disable_gpu_animations", False):
                return renpy.display.render.Render(w, h)

            r_pap = renpy.display.render.render(self._paper, w, h, st, at)
            r_nrm = renpy.display.render.render(self._normal, w, h, st, at)

            rv = renpy.display.render.Render(w, h)
            rv.mesh = True
            rv.add_shader("custom.book_page_turn")
            rv.add_uniform("u_pt_progress", float(raw_p))
            rv.add_uniform("u_pt_dir", float(self.direction))
            rv.blit(r_pap, (0, 0))
            rv.blit(r_nrm, (0, 0))
            renpy.display.render.redraw(self, 0)
            return rv

        def visit(self):
            return [self._paper, self._normal]


    # Удобный ATL-трансформ для шейдера зума+блюра прямо поверх fixed-контейнера экрана
    class BookZoomBlurUpdater(object):
        def __init__(self, zoom_epoch, duration, focus):
            self.zoom_epoch = float(zoom_epoch)
            self.duration = max(0.05, float(duration))
            self.focus = (float(focus[0]), float(focus[1]))

        def __call__(self, trans, st, at):
            if self.zoom_epoch <= 0.0:
                trans.u_fb_progress = 0.0
                return None
            elapsed = max(0.0, _book_time.perf_counter() - self.zoom_epoch)
            p = min(1.0, elapsed / self.duration)
            trans.u_fb_progress = float(p)
            trans.u_fb_focus = self.focus
            trans.u_fb_aspect = float(config.screen_width) / max(float(config.screen_height), 1.0)
            return 0 if p < 1.0 else None


transform book_focus_blur_tf(zoom_epoch=0.0, duration=0.78, focus=(0.685, 0.415)):
    mesh True
    shader "custom.book_focus_blur"
    u_fb_progress (min(1.0, max(0.0, _book_time.perf_counter() - zoom_epoch) / max(float(duration), 0.05)) if zoom_epoch > 0.0 else 0.0)
    u_fb_focus focus
    u_fb_aspect (float(config.screen_width) / max(float(config.screen_height), 1.0))
    function BookZoomBlurUpdater(zoom_epoch, duration, focus)

transform book_focus_fallback_tf(duration=0.78):
    alpha 1.0
    easein duration alpha 0.0
