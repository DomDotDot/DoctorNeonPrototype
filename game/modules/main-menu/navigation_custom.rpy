init offset = 1 # Force this to load after standard screens

# Переопределяем экран, вызываемый по ESC (game_menu), включая режим повтора (флешбеки)
define _game_menu_screen = "pause_menu"
define config.replay_scope = { "_game_menu_screen": "pause_menu" }

# =============================================================================
# GPU-шейдер эффекта срыва кассетного видео (VHS Tape Tearing Glitch)
# =============================================================================

init -5 python:
    renpy.register_shader("custom.vhs_tape_glitch",
        variables="""
            uniform sampler2D tex0;
            uniform float u_vhs_time;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;

            // 1. Полосы срыва синхронизации трекинга (Tracking tear wave)
            float wave1 = sin(uv.y * 7.0 + u_vhs_time * 3.5);
            float wave2 = sin(uv.y * 23.0 - u_vhs_time * 6.0);
            float tear_trigger = step(0.65, sin(uv.y * 3.0 + u_vhs_time * 5.0));

            // Высокочастотный псевдослучайный строчный джиттер (Jitter)
            float line_seed = floor(uv.y * 240.0) + floor(u_vhs_time * 20.0);
            float line_rand = fract(sin(line_seed * 91.3458) * 47453.5453);
            float jitter = (line_rand - 0.5) * step(0.85, line_rand) * 0.035;

            // Суммарный горизонтальный сдвиг ленты
            float shift_x = (wave1 * wave2 * 0.04 * tear_trigger + jitter);

            // 2. Нижняя полоса переключения видеоголовок (Head-switching noise at bottom)
            if (uv.y > 0.93) {
                float head_noise = sin(uv.y * 60.0 + u_vhs_time * 45.0) * 0.05;
                shift_x += head_noise;
            }

            // 3. Хроматический сдвиг RGB (расслоение каналов магнитной плёнки)
            float r_offset = shift_x + 0.005;
            float b_offset = shift_x - 0.005;

            vec2 uv_r = vec2(clamp(uv.x + r_offset, 0.0, 1.0), uv.y);
            vec2 uv_g = vec2(clamp(uv.x + shift_x, 0.0, 1.0), uv.y);
            vec2 uv_b = vec2(clamp(uv.x + b_offset, 0.0, 1.0), uv.y);

            float col_r = texture2D(tex0, uv_r).r;
            float col_g = texture2D(tex0, uv_g).g;
            float col_b = texture2D(tex0, uv_b).b;
            float alpha = texture2D(tex0, uv_g).a;

            vec3 col = vec3(col_r, col_g, col_b);

            // 4. Тонкие линии строчной развертки аналогового ТВ (Scanlines)
            float scanline = sin(uv.y * 600.0 * 3.14159) * 0.06;
            col -= vec3(scanline);

            // 5. Зерно и искры шума магнитной ленты (Tape noise sparkle)
            float noise = fract(sin(dot(uv + vec2(u_vhs_time * 17.0, u_vhs_time * 11.0), vec2(12.9898, 78.233))) * 43758.5453);
            if (noise > 0.985) {
                col += vec3(0.25);
            }

            // Легкое приглушение цвета для кинематографичности кассетного архива
            col = mix(col, vec3(dot(col, vec3(0.299, 0.587, 0.114))), 0.15);

            gl_FragColor = vec4(col, alpha);
        """
    )

    class VHSTapeUpdater(object):
        def __call__(self, trans, st, at):
            if getattr(persistent, "disable_gpu_animations", False):
                trans.u_vhs_time = 0.0
                return 0.2
            trans.u_vhs_time = st
            return 0

    def vhs_tape_func():
        return VHSTapeUpdater()


transform vhs_tape_glitch_tf:
    mesh True
    shader "custom.vhs_tape_glitch"
    function vhs_tape_func()


transform pause_backdrop_fade:
    alpha 0.0
    easein 0.22 alpha 1.0


# =============================================================================
# Экран паузы (ESC во время игры) — Выезжающий левый сайдбар поверх VHS-глитча
# =============================================================================

screen pause_menu():
    tag menu
    modal True

    on "show" action [Function(mark_pause_opened), Play("sound", "audio/sfx/bell-ring.opus")]
    on "replace" action [Function(mark_pause_opened), Function(ui_sfx_play, "panel_open")]

    $ _in_dev_sandbox = bool(config.developer and getattr(store, "_dev_sandbox_active", False))

    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Return()]

    # 1. Захваченный кадр игры со срывом кассетного видео (VHS Tape Glitch)
    add FileCurrentScreenshot(empty=Solid("#071022")):
        xsize config.screen_width
        ysize config.screen_height
        if not getattr(persistent, "disable_gpu_animations", False):
            at vhs_tape_glitch_tf

    # 2. Мягкое сумеречное затемнение поверх VHS-кадра
    add Solid("#060e1f88") at pause_backdrop_fade

    # 3. Клик по свободной правой части экрана снимает паузу
    button:
        xpos 480
        ypos 0
        xsize 1440
        ysize 1080
        background None
        hover_background None
        activate_sound UI_SFX_BACK
        action Return()

    # 4. Выезжающая слева сумеречная панель (единая грамматика с Главным меню)
    fixed:
        xpos 0
        ypos 0
        xsize 680
        ysize 1080
        at (twilight_drawer_left_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Плавная сумеречная вуаль
        add "gui/theme/sidebar_veil.png":
            xsize 680
            ysize 1080

        # Угловые гортензии сверху слева
        add "gui/theme/hydrangea_corner_tl.png":
            xpos -18
            ypos -18
            xysize (200, 200)
            fit "contain"
            alpha 0.85

        # Тонкая вертикальная ледяная линия
        add "gui/theme/sidebar_vline.png":
            xpos 468
            yalign 0.5
            xsize 4
            ysize 960

        # Заголовок паузы и декоративный цветочный разделитель
        $ _is_first_prologue = bool(getattr(persistent, "prologue_first_run", False))

        vbox:
            xpos 56
            ypos 128
            xsize 370
            spacing 8

            text _("ПАУЗА"):
                font UI_FONT_DISPLAY_BOLD
                size 46
                color UI_TEXT_PRIMARY
                outlines [ (2, "#050b18dd", 0, 2) ]

            text (_("ESC — вернуться в тест") if _in_dev_sandbox else (_("ESC — вернуться в пролог") if _is_first_prologue else (_("ESC — вернуться во флешбек") if _in_replay else _("ESC — вернуться в игру")))):
                font UI_FONT_MEDIUM
                size 18
                color UI_TEXT_MUTED

            null height 8

            add "gui/theme/hydrangea_divider_crest.png":
                xsize 260
                fit "contain"
                xalign 0.0

        # Пункты меню паузы с крутящимся цветком гортензии (AoCF)
        vbox:
            xpos 36
            ypos 330
            xsize 404
            spacing 10

            use hydrangea_nav_item(_("Продолжить"), Return(), is_primary=True)

            if (not _in_replay) and (not _is_first_prologue):
                use hydrangea_nav_item(_("Сохранить"), ShowMenu("save", return_screen="pause_menu"))
                use hydrangea_nav_item(_("Загрузить"), ShowMenu("load", return_screen="pause_menu"))

            use hydrangea_nav_item(_("История"), ShowMenu("history", return_screen="pause_menu"))
            use hydrangea_nav_item(_("Настройки"), ShowMenu("settings_menu", return_screen="pause_menu"))
            use hydrangea_nav_item(_("Управление"), ShowMenu("help", return_screen="pause_menu"))

            null height 10

            add "gui/theme/divider_line.png":
                xsize 280
                ysize 2
                xoffset 22
                alpha 0.55

            null height 8

            if _in_dev_sandbox:
                if renpy.has_screen("dev_minigame_launcher"):
                    use hydrangea_nav_item(_("Список мини-игр (F9)"), Show("dev_minigame_launcher"))
                use hydrangea_nav_item(_("Завершить тест мини-игр"), Function(dev_minigames.exit_sandbox) if hasattr(store, "dev_minigames") else EndReplay(confirm=False), sfx_activate=UI_SFX_BACK)
            elif _is_first_prologue:
                use hydrangea_nav_item(_("Пропустить пролог"), Show("prologue_skip_confirm"), sfx_activate=UI_SFX_BACK)
            elif _in_replay:
                use hydrangea_nav_item(_("Завершить флешбек"), EndReplay(confirm=True), sfx_activate=UI_SFX_BACK)
            else:
                use hydrangea_nav_item(_("Главное меню"), MainMenu())

            use hydrangea_nav_item(_("Выход"), Quit(confirm=True), sfx_activate=UI_SFX_DANGER)

        # Подпись внизу сайдбара
        text "SEMITONE RESONANCE":
            substitute False
            xpos 56
            ypos 1030
            font UI_FONT_MEDIUM
            size 15
            color "#8aa8ce99"
