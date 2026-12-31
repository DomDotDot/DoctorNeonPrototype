################################################################################
## Единая дизайн-система мини-игр Главы 5 — Индустриальный терминал «Нексус»
## Semitone Resonance — Общие токены, GPU-фон, звуки, геймпад и 150с HUD-таймер
################################################################################

init -6 python:
    import math

    # --------------------------------------------------------------------------
    # Палитра индустриального сумеречного sci-fi терминала «Нексус»
    # --------------------------------------------------------------------------
    NEXUS_BG_DARK        = "#070c17f0"
    NEXUS_PANEL_BG       = "#0d1629ee"
    NEXUS_CARD_BG        = "#111e38e6"
    NEXUS_CARD_ACTIVE_BG = "#172b50f0"
    NEXUS_INSET_BG       = "#091122ec"

    NEXUS_BORDER_CYAN    = "#6aaee8aa"
    NEXUS_BORDER_BRIGHT  = "#96d2ffee"
    NEXUS_BORDER_DIM     = "#3b588288"
    NEXUS_BORDER_ALERT   = "#e85448dd"

    NEXUS_TEXT_PRIMARY   = "#eaf4ff"
    NEXUS_TEXT_SECONDARY = "#b4cee8"
    NEXUS_TEXT_MUTED     = "#7f9ec2"

    NEXUS_ACCENT_CYAN    = "#7ad4ff"
    NEXUS_ACCENT_GOLD    = "#ffdf82"
    NEXUS_ACCENT_OK      = "#7ce8a8"
    NEXUS_ACCENT_WARN    = "#ffb86c"
    NEXUS_ACCENT_ERR     = "#ff6458"

    NEXUS_SFX_DIR = "gui/minigames/sfx/"
    NEXUS_TIMER_DURATION = 150.0

    # GPU-шейдер атмосферного фона терминала (виньетка, тонкие сканлайны, красная тревога)
    renpy.register_shader("custom.nexus_terminal_bg",
        glsl=300,
        variables="""
            uniform float u_time;
            uniform float u_alert;
            uniform float u_scanlines;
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
            float vig = smoothstep(0.45, 1.38, r);

            // Глубокая сумеречно-стальная основа
            vec3 base_col = mix(vec3(0.038, 0.062, 0.118), vec3(0.015, 0.024, 0.048), vig);

            // Мягкая пульсация красной тревоги по периметру при убывании 150с таймера
            float pulse = 0.62 + 0.38 * sin(u_time * (2.6 + u_alert * 3.8));
            float edge_alert = smoothstep(0.55, 1.35, r) * u_alert * pulse;
            base_col += vec3(0.28, 0.035, 0.045) * edge_alert;

            // Тончайшие CRT-сканлайны терминала
            if (u_scanlines > 0.5) {
                float scan = 0.5 + 0.5 * sin(uv.y * 1080.0 * 1.5708);
                base_col *= (0.965 + 0.035 * scan);
            }

            float alpha = 0.92;
            fragment_color = vec4(clamp(base_col, 0.0, 1.0) * alpha, alpha);
        """
    )

    def nexus_play_sfx(sfx_id, volume=1.0, channel="sound"):
        """Безопасно проигрывает процедурный звук мини-игры из gui/minigames/sfx/."""
        path = "{}{}.opus".format(NEXUS_SFX_DIR, sfx_id)
        try:
            if renpy.loadable(path):
                renpy.play("<volume {}>{}" .format(float(volume), path), channel=channel)
        except Exception:
            try:
                if renpy.loadable(path):
                    renpy.play(path, channel=channel)
            except Exception:
                pass

    def nexus_is_gamepad_active():
        """Определяет, подключён ли активный геймпад (для динамических подсказок [SPACE] / [A])."""
        try:
            cnt = renpy.display.controller.get_count() if hasattr(renpy.display, "controller") else 0
            return cnt > 0
        except Exception:
            return False

    def nexus_get_timer_state():
        """
        Возвращает кортеж (active, remaining_sec, duration_sec, ratio) для 150-секундного
        таймера перегрузки Спутника «Нексус».
        """
        if not getattr(store, "ch5_satellite_timer_active", False):
            return False, 0.0, NEXUS_TIMER_DURATION, 0.0
        try:
            dur = max(1.0, float(getattr(store, "ch5_satellite_timer_duration", NEXUS_TIMER_DURATION)))
            elapsed = renpy.time.time() - float(getattr(store, "ch5_satellite_timer_start", renpy.time.time()))
            rem = max(0.0, dur - elapsed)
            return True, rem, dur, max(0.0, min(1.0, rem / dur))
        except Exception:
            return False, 0.0, NEXUS_TIMER_DURATION, 0.0

    def nexus_format_timer(seconds):
        """Форматирует оставшиеся секунды как MM:SS.d."""
        sec = max(0.0, float(seconds))
        mins = int(sec // 60)
        rem = sec - mins * 60
        return "{:02d}:{:04.1f}".format(mins, rem)

    def nexus_penalize_timer(seconds=5.0):
        """
        Снимает штрафные секунды с 150-секундного таймера Нексуса (если он активен)
        и немедленно проверяет перегрузку контура.
        """
        if not getattr(store, "ch5_satellite_timer_active", False):
            return False
        try:
            store.ch5_satellite_timer_start = float(getattr(store, "ch5_satellite_timer_start", renpy.time.time())) - float(seconds)
            chk = getattr(store, "ch5_check_timer_and_jump", None)
            if callable(chk):
                chk()
            return True
        except Exception:
            return False


# ==============================================================================
# Стили и трансформы терминала «Нексус»
# ==============================================================================

transform nexus_bg_shader_tf(alert_lvl=0.0, use_scan=1.0):
    mesh True
    shader "custom.nexus_terminal_bg"
    u_alert alert_lvl
    u_scanlines use_scan
    pause 0
    repeat

transform nexus_bg_shader_static_tf(alert_lvl=0.0):
    mesh True
    shader "custom.nexus_terminal_bg"
    u_alert alert_lvl
    u_scanlines 0.0

transform nexus_identity_tf:
    xoffset 0
    yoffset 0

transform nexus_panel_shake_tf:
    subpixel True
    xoffset 0
    yoffset 0
    linear 0.035 xoffset -9 yoffset 4
    linear 0.035 xoffset 8 yoffset -3
    linear 0.035 xoffset -6 yoffset 2
    linear 0.035 xoffset 4 yoffset -1
    linear 0.04 xoffset 0 yoffset 0

style nexus_exit_btn is button:
    background Solid("#16233cee")
    hover_background Solid("#233a62f5")
    insensitive_background Solid("#0e172988")
    padding (20, 10)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_BACK

style nexus_exit_btn_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color NEXUS_TEXT_SECONDARY
    hover_color "#ffffff"
    align (0.5, 0.5)

style nexus_action_btn is button:
    background Solid("#1b3a66f0")
    hover_background Solid("#275694ff")
    padding (26, 12)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style nexus_action_btn_text is button_text:
    font UI_FONT_BOLD
    size 18
    color NEXUS_ACCENT_CYAN
    hover_color "#ffffff"
    align (0.5, 0.5)


# ==============================================================================
# Переиспользуемая подложка терминала «Нексус»
# ==============================================================================

screen nexus_terminal_backdrop(alert_level=0.0):
    $ _no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
    $ _no_flash = bool(getattr(persistent, "reduce_flashes", False))
    $ _eff_alert = 0.0 if _no_flash else max(0.0, min(1.0, float(alert_level)))

    if _no_gpu:
        add Solid("#070c17f0")
    else:
        add Solid("#ffffff", xysize=(config.screen_width, config.screen_height)):
            at nexus_bg_shader_tf(_eff_alert, 0.0 if _no_flash else 1.0)


# ==============================================================================
# Обновлённый глобальный HUD 150-секундного таймера перегрузки «Нексуса»
# (сохраняет имя экрана и контракт `ch5_check_timer_and_jump`)
# ==============================================================================

init python:
    def _nexus_timer_hud_dynamic(st, at):
        active, rem, dur, ratio = nexus_get_timer_state()
        if not active:
            return Null(), None

        critical = (rem <= 15.0)
        warn = (rem <= 30.0)
        no_flash = bool(getattr(persistent, "reduce_flashes", False))

        if critical:
            pulse = 1.0 if no_flash else (0.72 + 0.28 * abs(math.sin(st * 6.5)))
            border_c = "#ff5a4eff" if pulse > 0.85 else "#d63b32cc"
            bg_c = "#2a0c12ee"
            bar_c = "#ff5c4f"
            txt_c = "#ff9a90"
        elif warn:
            border_c = "#f09042dd"
            bg_c = "#24160dee"
            bar_c = "#f59d4a"
            txt_c = "#ffd099"
        else:
            border_c = "#d65a4ecc"
            bg_c = "#1c1018e8"
            bar_c = "#e86454"
            txt_c = "#f8b4ac"

        bar_total = 408
        bar_fill = max(0, int(round(bar_total * ratio)))

        label_str = __("ПЕРЕГРУЗКА КОНТУРА НЕКСУСА  ·  {}").format(nexus_format_timer(rem))

        content = VBox(
            Text(
                label_str,
                font=UI_FONT_BOLD,
                size=18,
                color=txt_c,
                xalign=0.5,
                outlines=[(1, "#05070dcc", 0, 1)],
                substitute=False,
            ),
            Fixed(
                Solid("#36151c", xsize=bar_total, ysize=6),
                Solid(bar_c, xsize=bar_fill, ysize=6) if bar_fill > 0 else Null(),
                xysize=(bar_total, 6),
                xalign=0.5,
            ),
            spacing=6,
            xalign=0.5,
        )
        inner = Window(
            content,
            style="empty",
            background=Solid(bg_c),
            padding=(20, 9),
            xsize=456,
        )
        box = Window(
            inner,
            style="empty",
            background=Solid(border_c),
            padding=(2, 2),
        )
        return box, 0.08


screen global_satellite_timer_screen():
    zorder 160
    if ch5_satellite_timer_active:
        timer 0.10 action Function(ch5_check_timer_and_jump) repeat True

        fixed:
            xalign 0.5
            ypos 16
            fit_first True
            add DynamicDisplayable(_nexus_timer_hud_dynamic)
