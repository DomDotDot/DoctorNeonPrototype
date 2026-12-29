################################################################################
## Общеигровой кинематографичный модуль Game Over
## Semitone Resonance — Размытый кадр сцены, GPU-переход DiamondWipe,
## 60 FPS осциллограмма угасшего полутонового резонанса и единый API для всех глав.
##
## Точка входа из любого сценария:
##   $ gameover_capture_scene()          # опционально: до scene black
##   call show_game_over(
##       title=__("РЕЗОНАНС ПРЕРВАН"),
##       subtitle=__("ГЛАВА 3  ·  ПОЙМАНА ЧАСОВЫМ"),
##       reason=...,
##       hint=...,
##       tone="death",                   # "death" | "failure"
##       code_tag="CH03 // SENTRY",
##   ) from _call_show_game_over_...
##   if _return == "retry":
##       ...
################################################################################

init -5 python:
    # ==========================================================================
    # GLSL 300 Шейдер 1: Глубокая сумеречно-алая виньетка + угловая ромб-решётка
    # (строго premultiplied alpha, без pow(<=0))
    # ==========================================================================
    renpy.register_shader("custom.gameover_veil",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform float u_time;
            uniform float u_tone;
            uniform float u_no_flash;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            vec2 d = (uv - vec2(0.5, 0.5)) * 2.0;
            float r = sqrt(dot(d, d) + 0.0001);

            // Мягкое сумеречное затемнение в центре + плотная виньетка по периметру
            float vig = smoothstep(0.28, 1.38, r);
            float breathe = (u_no_flash > 0.5) ? 0.5 : (0.5 + 0.5 * sin(u_time * 1.15));

            vec3 center_c = vec3(0.025, 0.036, 0.068);
            vec3 edge_death = vec3(0.24, 0.042, 0.064);
            vec3 edge_fail  = vec3(0.25, 0.088, 0.045);
            vec3 edge_c = mix(edge_death, edge_fail, u_tone);

            vec3 col = mix(center_c, edge_c, vig * (0.68 + 0.14 * breathe));
            float alpha = mix(0.46, 0.86, vig);

            // Едва заметная диагональная 45° ромбовидная сетка в углах (эхо DiamondWipe!)
            float corner_m = smoothstep(0.62, 1.32, r);
            if (corner_m > 0.01) {
                float aspect = u_size.x / max(u_size.y, 1.0);
                vec2 p = vec2(uv.x * aspect, uv.y) * 9.5;
                vec2 rot_p = vec2(p.x + p.y, p.y - p.x);
                vec2 f = abs(fract(rot_p) - vec2(0.5, 0.5));
                float edge_d = min(0.5 - f.x, 0.5 - f.y);
                float line_m = clamp((0.016 - edge_d) / 0.008 + 0.5, 0.0, 1.0);

                vec3 grid_c = mix(vec3(0.86, 0.42, 0.48), vec3(0.95, 0.64, 0.40), u_tone);
                float g_a = line_m * corner_m * (0.13 + 0.05 * breathe);
                col = clamp(col + grid_c * g_a, 0.0, 1.0);
                alpha = clamp(alpha + g_a * 0.4, 0.0, 1.0);
            }

            // Тонкие боковые и верхняя засечки прицела кадра
            vec2 px = uv * u_size;
            float mid_y = abs(px.y - u_size.y * 0.5);
            float mid_x = abs(px.x - u_size.x * 0.5);
            float tick_lr = step(mid_y, 0.9) * (step(px.x, 34.0) + step(u_size.x - 34.0, px.x));
            float tick_tb = step(mid_x, 0.9) * (step(px.y, 24.0) + step(u_size.y - 24.0, px.y));
            float tick_m = clamp(tick_lr + tick_tb, 0.0, 1.0) * 0.28;
            col = mix(col, vec3(0.76, 0.86, 0.98), tick_m);

            fragment_color = vec4(clamp(col, 0.0, 1.0) * alpha, alpha);
        """
    )

    # ==========================================================================
    # GLSL 300 Шейдер 2: 60 FPS осциллограмма угасшего полутонового резонанса
    # (затухающая гармоническая волна слева -> светящаяся flatline-линия)
    # ==========================================================================
    renpy.register_shader("custom.gameover_flatline",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform float u_time;
            uniform float u_tone;
            uniform float u_no_flash;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            float x = uv.x;
            float y = (uv.y - 0.5) * 2.0; // -1..+1

            // Плавное исчезновение линии у левого и правого краёв
            float end_fade = smoothstep(0.0, 0.14, x) * (1.0 - smoothstep(0.86, 1.0, x));

            // Затухающий полутоновый импульс слева (x ≈ 0.24) + едва живое эхо
            float dx = (x - 0.245) / 0.072;
            float env = exp(-(dx * dx));
            float phase = (u_no_flash > 0.5) ? 0.0 : (u_time * 2.6);
            float pulse_breath = (u_no_flash > 0.5) ? 0.85 : (0.72 + 0.28 * sin(u_time * 1.45));

            // Две слегка расстроенные частоты (полутоновое биение!)
            float w1 = sin((x - 0.245) * 142.0 - phase * 1.2);
            float w2 = cos((x - 0.245) * 68.0 + phase * 0.5);
            float wave_y = env * (0.58 * w1 + 0.22 * w2) * pulse_breath;

            // Вторая очень слабая бегущая микро-рябь, затухающая в flatline
            float sweep_x = (u_no_flash > 0.5) ? 0.65 : fract(u_time * 0.22);
            float sdx = (x - sweep_x) / 0.055;
            float s_glow_x = exp(-(sdx * sdx)) * 0.42;

            float dist_px = abs(y - wave_y) * (u_size.y * 0.5);

            float core = clamp((1.55 - dist_px) / 1.05 + 0.5, 0.0, 1.0);
            float hot  = clamp((0.75 - dist_px) / 0.70 + 0.5, 0.0, 1.0);
            float glow = exp(-(dist_px * dist_px) * 0.032) * (0.52 + 0.35 * env + s_glow_x * 0.35);
            if (glow < 0.004) { glow = 0.0; }

            vec3 death_c = vec3(0.98, 0.40, 0.44);
            vec3 fail_c  = vec3(1.00, 0.62, 0.34);
            vec3 accent = mix(death_c, fail_c, u_tone);

            vec3 col = mix(accent, vec3(1.0, 0.93, 0.94), clamp(hot * 0.75 + s_glow_x * 0.35, 0.0, 1.0));
            float alpha = clamp(max(core, glow) * end_fade, 0.0, 1.0);

            fragment_color = vec4(clamp(col, 0.0, 1.0) * alpha, alpha);
        """
    )

    # ==========================================================================
    # GLSL 300 Шейдер 3: Безрамочная матовая сумеречная лента с тающими гранями
    # ==========================================================================
    renpy.register_shader("custom.gameover_ribbon",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform float u_tone;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            float h_fade = smoothstep(0.0, 0.16, uv.x) * (1.0 - smoothstep(0.84, 1.0, uv.x));

            float py = uv.y * u_size.y;
            float edge_top = clamp((1.35 - py) / 0.9 + 0.5, 0.0, 1.0);
            float edge_bot = clamp((1.35 - (u_size.y - py)) / 0.9 + 0.5, 0.0, 1.0);
            float line_m = max(edge_top, edge_bot);

            vec3 fill_c = vec3(0.045, 0.068, 0.125);
            vec3 line_death = vec3(0.86, 0.52, 0.58);
            vec3 line_fail  = vec3(0.95, 0.68, 0.46);
            vec3 line_c = mix(line_death, line_fail, u_tone);

            float fill_a = 0.56 * h_fade;
            float line_a = line_m * 0.42 * h_fade;
            float alpha = clamp(max(fill_a, line_a), 0.0, 1.0);
            vec3 col = mix(fill_c, line_c, clamp(line_m * 0.85, 0.0, 1.0));

            fragment_color = vec4(clamp(col, 0.0, 1.0) * alpha, alpha);
        """
    )


init -2 python:
    # Несохраняемый кэш последнего размытого кадра сцены
    _go_snap_seq = 0
    _go_cached_backdrop = None
    _go_preview_tone = "death"

    def gameover_capture_scene():
        """
        Снимает текущий живой кадр игры (960×540 -> GPU blur 14.0) до перехода
        в чёрный экран или закрытия миниигры. Безопасно деградирует при сбое.
        """
        global _go_snap_seq, _go_cached_backdrop
        try:
            raw = renpy.screenshot_to_bytes((960, 540))
            if raw and len(raw) > 256:
                _go_snap_seq += 1
                snap_img = im.Data(raw, "_gameover_snap_{}.png".format(_go_snap_seq))
                no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
                if no_gpu:
                    _go_cached_backdrop = Transform(
                        snap_img,
                        xysize=(config.screen_width, config.screen_height),
                        fit="cover",
                        matrixcolor=SaturationMatrix(0.32) * BrightnessMatrix(-0.34),
                    )
                else:
                    _go_cached_backdrop = Transform(
                        snap_img,
                        xysize=(config.screen_width, config.screen_height),
                        fit="cover",
                        blur=14.0,
                        gl_mipmap=True,
                        matrixcolor=SaturationMatrix(0.34) * BrightnessMatrix(-0.24),
                    )
                return _go_cached_backdrop
        except Exception:
            pass
        _go_cached_backdrop = None
        return None

    def gameover_clear_scene():
        global _go_cached_backdrop
        _go_cached_backdrop = None

    def gameover_get_backdrop():
        return _go_cached_backdrop

    def gameover_play_sting():
        """Проигрывает процедурный полутоновый стинг Game Over."""
        path = "gui/minigames/sfx/gameover_sting.opus"
        try:
            if renpy.loadable(path):
                renpy.play("<volume 0.90>{}".format(path), channel="ui_sfx")
        except Exception:
            try:
                if renpy.loadable(path):
                    renpy.play(path, channel="ui_sfx")
            except Exception:
                pass

    def gameover_open_dev_preview(tone="death"):
        """Открывает безопасный предпросмотр Game Over из Настроек -> Данные (Developer)."""
        global _go_preview_tone
        _go_preview_tone = tone if tone in ("death", "failure") else "death"
        gameover_capture_scene()
        gameover_play_sting()
        renpy.show_screen("game_over_screen", preview_mode=True, tone=_go_preview_tone)
        renpy.transition(diamond_wipe)
        renpy.restart_interaction()

    def gameover_switch_dev_preview(tone):
        global _go_preview_tone
        _go_preview_tone = tone if tone in ("death", "failure") else "death"
        renpy.show_screen("game_over_screen", preview_mode=True, tone=_go_preview_tone)
        renpy.restart_interaction()

    def gameover_close_dev_preview():
        renpy.hide_screen("game_over_screen")
        renpy.transition(diamond_wipe_fast)
        gameover_clear_scene()
        renpy.restart_interaction()

    def gameover_ch3_bouncer_kwargs():
        """Пресет Game Over для гибели/поимки часовым в Главе 3 (3-chase.rpy)."""
        return {
            "title": __("РЕЗОНАНС ПРЕРВАН"),
            "subtitle": __("ГЛАВА 3  ·  ПОЙМАНА ЧАСОВЫМ"),
            "reason": __("Путь к отступлению оказался отрезан — тяжёлая рука часового настигла Неон в главном холле."),
            "hint": __("Чекпоинт: возврат к началу погони в главном холле завода."),
            "tone": "death",
            "code_tag": "03 // SENTRY_INTERCEPT",
            "can_retry": True,
        }


# ==============================================================================
# Стили и GPU-трансформы экрана Game Over («Сумеречный минимализм»)
# ==============================================================================

transform gameover_veil_tf(tone_val=0.0, no_fl=0.0):
    mesh True
    shader "custom.gameover_veil"
    u_size (float(config.screen_width), float(config.screen_height))
    u_tone tone_val
    u_no_flash no_fl
    pause 0
    repeat

transform gameover_flatline_tf(tone_val=0.0, no_fl=0.0):
    mesh True
    shader "custom.gameover_flatline"
    u_size (980.0, 108.0)
    u_tone tone_val
    u_no_flash no_fl
    pause 0
    repeat

transform gameover_ribbon_tf(tone_val=0.0):
    mesh True
    shader "custom.gameover_ribbon"
    u_size (1080.0, 114.0)
    u_tone tone_val

style gameover_btn_primary is button:
    background Solid("#1a2d4be0")
    hover_background Solid("#274470f5")
    padding (30, 14)
    xminimum 280
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style gameover_btn_primary_text is button_text:
    font UI_FONT_BOLD
    size 17
    color "#e8f4ff"
    hover_color "#ffffff"
    align (0.5, 0.5)

style gameover_btn_secondary is button:
    background Solid("#131c30d8")
    hover_background Solid("#1f2e4df0")
    padding (26, 14)
    xminimum 210
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style gameover_btn_secondary_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color "#b8cce6"
    hover_color "#ffffff"
    align (0.5, 0.5)

style gameover_btn_danger is button:
    background Solid("#2c131ad8")
    hover_background Solid("#471d27f2")
    padding (26, 14)
    xminimum 210
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_BACK

style gameover_btn_danger_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color "#f2a6ac"
    hover_color "#ffffff"
    align (0.5, 0.5)


# ==============================================================================
# Главный кинематографичный экран Game Over (`screen game_over_screen`)
# ==============================================================================

screen game_over_screen(
    title=None,
    subtitle=None,
    reason=None,
    hint=None,
    tone="death",
    code_tag=None,
    can_retry=True,
    retry_label_text=None,
    preview_mode=False
):
    modal True
    zorder 250

    $ _in_sandbox = bool(getattr(store, "_dev_sandbox_active", False))
    $ _no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
    $ _no_flash = bool(getattr(persistent, "reduce_flashes", False))
    $ _eff_tone = _go_preview_tone if preview_mode else tone
    $ _is_fail = (_eff_tone == "failure")
    $ _tone_f = 1.0 if _is_fail else 0.0

    # Дефолтные тексты (и образцы для режима предпросмотра)
    if preview_mode and _is_fail:
        $ _title_txt = __("АМПУЛА «ЦИТО-В» РАЗДАВЛЕНА")
        $ _sub_txt = __("СТЕНД №4 · РОБОТОТЕХНИКА  //  УТРАТА БИОРЕАГЕНТА")
        $ _reason_txt = __("Стекло ампулы «Цито-В» не выдержало критического перепада давления и лопнуло в стальных клешнях манипулятора.")
        $ _hint_txt = __("Удерживайте давление в безопасном коридоре 110–480 PSI и гасите гидроудар Демпфером (SPACE).")
        $ _tag_l = "05 // RIG_04_OVERPRESSURE"
        $ _tag_r = "SYS_PROTOCOL_ABORT"
    elif preview_mode:
        $ _title_txt = __("РЕЗОНАНС ПРЕРВАН")
        $ _sub_txt = __("ГЛАВА 3  ·  ПОЙМАНА ЧАСОВЫМ")
        $ _reason_txt = __("Путь к отступлению оказался отрезан — тяжёлая рука часового настигла Неон в главном холле.")
        $ _hint_txt = __("Чекпоинт: возврат к началу погони в главном холле завода.")
        $ _tag_l = "03 // SENTRY_INTERCEPT"
        $ _tag_r = "SYS_RESONANCE_SEVERED"
    else:
        $ _title_txt = title if title is not None else (__("КРИТИЧЕСКИЙ СБОЙ") if _is_fail else __("РЕЗОНАНС ПРЕРВАН"))
        $ _sub_txt = subtitle if subtitle is not None else (__("ИНЦИДЕНТ ПРОТОКОЛА") if _is_fail else __("КОНЕЦ ЛИНИИ"))
        $ _reason_txt = reason if reason is not None else __("Попытка прервана из-за критической ошибки.")
        $ _hint_txt = hint if hint is not None else __("Чекпоинт: возврат к моменту перед началом испытания.")
        $ _tag_l = code_tag if code_tag else ("00 // PROTOCOL_ABORT" if _is_fail else "00 // TERMINAL_DISCONNECT")
        $ _tag_r = "SYS_PROTOCOL_ABORT" if _is_fail else "SYS_RESONANCE_SEVERED"

    $ _retry_txt = retry_label_text if retry_label_text else (__("ПОВТОРИТЬ ПОПЫТКУ") if (_in_sandbox or _is_fail) else __("ПОВТОРИТЬ С ЧЕКПОИНТА"))
    $ _eyebrow_col = "#f2b88c" if _is_fail else "#e89ca2"
    $ _pri_border = "#98d0ffdd" if not _is_fail else "#ffd98cdd"

    if preview_mode:
        key "K_ESCAPE" action Function(gameover_close_dev_preview)
        key "game_menu" action Function(gameover_close_dev_preview)
    elif can_retry:
        key "K_RETURN" action [Function(renpy.transition, diamond_wipe_fast), Return("retry")]
        key "K_KP_ENTER" action [Function(renpy.transition, diamond_wipe_fast), Return("retry")]
        key "K_SPACE" action [Function(renpy.transition, diamond_wipe_fast), Return("retry")]

    # 1. Глубоко размытый захваченный фон живой сцены (или сумеречный fallback)
    $ _bg_snap = gameover_get_backdrop()
    add Solid("#060a14")
    if _bg_snap is not None:
        add _bg_snap align (0.5, 0.5)

    # 2. Атмосферная виньетка + угловая 45° ромб-решётка
    if _no_gpu:
        add Solid("#1a080ecc" if not _is_fail else "#1e100acc")
    else:
        add Solid("#ffffff", xysize=(config.screen_width, config.screen_height)):
            at gameover_veil_tf(_tone_f, 1.0 if _no_flash else 0.0)

    # 3. Ненавязчивые микро-метки по верхним углам
    text _tag_l font UI_FONT_MEDIUM size 13 color "#dce8f855" xpos 42 ypos 30 substitute False
    text _tag_r font UI_FONT_MEDIUM size 13 color "#dce8f855" xpos (config.screen_width - 42) xanchor 1.0 ypos 30 substitute False

    # 4. Центральная открытая кинематографичная композиция (без тяжёлых рамок!)
    vbox:
        align (0.5, 0.50)
        spacing 14
        xmaximum 1280

        # Верхняя строка-маркер + крупный заголовок Philosopher + подзаголовок
        vbox:
            xalign 0.5
            spacing 10

            text __("SEMITONE RESONANCE  //  GAME OVER"):
                font UI_FONT_BOLD
                size 15
                color _eyebrow_col
                xalign 0.5
                kerning 2.4
                substitute False

            text _title_txt:
                font UI_FONT_DISPLAY_BOLD
                size 68
                color "#f4f8ff"
                xalign 0.5
                text_align 0.5
                outlines [(3, "#060914cc", 0, 3), (1, "#e8687055" if not _is_fail else "#ffaa5c55", 0, 0)]
                substitute False

            text _sub_txt:
                font UI_FONT_SEMIBOLD
                size 18
                color "#afc4de"
                xalign 0.5
                text_align 0.5
                kerning 1.4
                substitute False

        # 60 FPS GPU осциллограмма угасшего полутонового резонанса
        fixed:
            xalign 0.5
            xysize (980, 108)
            if _no_gpu:
                add Solid("#e8586099" if not _is_fail else "#f59d5699", xsize=760, ysize=2) align (0.5, 0.5)
            else:
                add Solid("#ffffff", xysize=(980, 108)):
                    align (0.5, 0.5)
                    at gameover_flatline_tf(_tone_f, 1.0 if _no_flash else 0.0)

        # Безрамочная матовая стеклянная лента с причиной и подсказкой чекпоинта
        fixed:
            xalign 0.5
            xysize (1080, 114)

            if _no_gpu:
                add Solid("#0a1020cc", xsize=1080, ysize=114)
            else:
                add Solid("#ffffff", xysize=(1080, 114)):
                    at gameover_ribbon_tf(_tone_f)

            vbox:
                align (0.5, 0.5)
                spacing 8
                xmaximum 960

                text _reason_txt:
                    font UI_FONT_MEDIUM
                    size 19
                    color "#eef4ff"
                    xalign 0.5
                    text_align 0.5
                    substitute False

                text _hint_txt:
                    font UI_FONT_BODY
                    size 15
                    color "#9eb7d4"
                    xalign 0.5
                    text_align 0.5
                    substitute False

        null height 18

        # 5. Ряд кнопок действий (Twilight Glass)
        if preview_mode:
            hbox:
                xalign 0.5
                spacing 14

                frame:
                    background Solid("#7ebef5bb" if not _is_fail else "#4a628866")
                    padding (1, 1)
                    button:
                        style "gameover_btn_secondary"
                        xminimum 220
                        action Function(gameover_switch_dev_preview, "death")
                        text __("Превью: Смерть (Death)") style "gameover_btn_secondary_text" substitute False

                frame:
                    background Solid("#ffba78bb" if _is_fail else "#4a628866")
                    padding (1, 1)
                    button:
                        style "gameover_btn_secondary"
                        xminimum 230
                        action Function(gameover_switch_dev_preview, "failure")
                        text __("Превью: Сбой (Failure)") style "gameover_btn_secondary_text" substitute False

                frame:
                    background Solid("#6aaee888")
                    padding (1, 1)
                    button:
                        style "gameover_btn_secondary"
                        xminimum 190
                        action Function(gameover_play_sting)
                        text __("Повторить стинг") style "gameover_btn_secondary_text" substitute False

                frame:
                    background Solid("#d4606acc")
                    padding (1, 1)
                    button:
                        style "gameover_btn_danger"
                        xminimum 210
                        action Function(gameover_close_dev_preview)
                        text __("Закрыть превью [ESC]") style "gameover_btn_danger_text" substitute False
        else:
            hbox:
                xalign 0.5
                spacing 18

                if can_retry:
                    frame:
                        background Solid(_pri_border)
                        padding (1, 1)
                        button:
                            style "gameover_btn_primary"
                            action [Function(renpy.transition, diamond_wipe_fast), Return("retry")]
                            text _retry_txt style "gameover_btn_primary_text" substitute False

                if not _in_sandbox:
                    frame:
                        background Solid("#5a749999")
                        padding (1, 1)
                        button:
                            style "gameover_btn_secondary"
                            action ShowMenu("load")
                            text __("ЗАГРУЗИТЬ") style "gameover_btn_secondary_text" substitute False

                    frame:
                        background Solid("#b84c58bb")
                        padding (1, 1)
                        button:
                            style "gameover_btn_danger"
                            action MainMenu(confirm=True)
                            text __("ГЛАВНОЕ МЕНЮ") style "gameover_btn_danger_text" substitute False
                else:
                    frame:
                        background Solid("#b84c58bb")
                        padding (1, 1)
                        button:
                            style "gameover_btn_danger"
                            action Function(dev_minigames.exit_sandbox)
                            text __("ВЫЙТИ ИЗ ПЕСОЧНИЦЫ") style "gameover_btn_danger_text" substitute False


# ==============================================================================
# Единая сюжетная точка вызова с DiamondWipe-входом, стингом и DiamondWipe-выходом
# ==============================================================================

label show_game_over(
    title=None,
    subtitle=None,
    reason=None,
    hint=None,
    tone="death",
    code_tag=None,
    can_retry=True,
    retry_label_text=None,
    play_sting=True
):
    if gameover_get_backdrop() is None:
        $ gameover_capture_scene()

    stop music fadeout 1.0
    stop ambient fadeout 0.8

    if play_sting:
        $ gameover_play_sting()

    call screen game_over_screen(
        title=title,
        subtitle=subtitle,
        reason=reason,
        hint=hint,
        tone=tone,
        code_tag=code_tag,
        can_retry=can_retry,
        retry_label_text=retry_label_text,
        preview_mode=False,
    ) with diamond_wipe

    $ _go_return = _return
    $ gameover_clear_scene()
    return _go_return
