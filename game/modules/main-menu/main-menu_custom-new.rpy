init python:
    def play_main_menu_music():
        if not getattr(persistent, "main_menu_music_enabled", True):
            renpy.music.stop(channel="music", fadeout=0.5)
            return

        music_map = {
            0: main_menu_music_default,
            1: main_menu_music_unlocked_1,
            2: main_menu_music_unlocked_2,
            3: main_menu_music_unlocked_3,
            4: main_menu_music_unlocked_4
        }
        track = music_map.get(persistent.main_menu_level, main_menu_music_default)
        renpy.music.play(track, fadein=1.0, if_changed=True)

    # -------------------------------------------------------------------------
    # КОД КОНАМИ (СЕКРЕТНЫЙ РЕТРО-КОД В ГЛАВНОМ МЕНЮ)
    # -------------------------------------------------------------------------
    _konami_state = {
        "step": 0,
        "last_time": 0.0
    }

    def execute_konami_code():
        _safe_init_achievements_persistent()

        # 1. Разблокировка раздела читов в Управлении данными вне дев-режима
        persistent.cheats_unlocked = True

        # 2. Выдача скрытого достижения "Код"
        grant_achievement("konami_code", notify=True)

        renpy.save_persistent()

        # 2.1. Мгновенная разблокировка консоли Ren'Py (Shift+O) по ачивке Konami
        if callable(getattr(store, "sync_konami_console_access", None)):
            sync_konami_console_access()

        # 3. Звуковой отклик
        try:
            sound_file = "audio/sfx/keycard-accepted.opus"
            if renpy.loadable(sound_file):
                renpy.sound.play(sound_file, channel="sfx")
        except Exception:
            pass

        # 4. Всплывающее уведомление
        renpy.notify(_("Код Konami принят! Читы в управлении данными и консоль (Shift+O) разблокированы."))
        _safe_restart_interaction()

    class KonamiCodeListener(renpy.Displayable):
        def __init__(self, **properties):
            super(KonamiCodeListener, self).__init__(**properties)

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            import pygame
            import time

            is_key_down = (ev.type == pygame.KEYDOWN)
            is_joy = False

            joy_btn_type = getattr(pygame, "JOYBUTTONDOWN", None)
            joy_hat_type = getattr(pygame, "JOYHATMOTION", None)
            if joy_btn_type and ev.type == joy_btn_type:
                is_joy = True
            elif joy_hat_type and ev.type == joy_hat_type:
                is_joy = True
            elif hasattr(renpy.display, "core") and ev.type == renpy.display.core.EVENTNAME and not getattr(ev, "up", False):
                is_joy = True

            if not (is_key_down or is_joy):
                return None

            now = time.time()
            if _konami_state["last_time"] > 0 and (now - _konami_state["last_time"] > 4.0):
                _konami_state["step"] = 0

            tokens = set()
            try:
                if renpy.map_event(ev, ["K_UP", "K_KP8", "w", "W", "ц", "Ц", "pad_dpup_press"]):
                    tokens.add("up")
                if renpy.map_event(ev, ["K_DOWN", "K_KP2", "s", "S", "ы", "Ы", "pad_dpdown_press"]):
                    tokens.add("down")
                if renpy.map_event(ev, ["K_LEFT", "K_KP4", "a", "A", "ф", "Ф", "pad_dpleft_press"]):
                    tokens.add("left")
                if renpy.map_event(ev, ["K_RIGHT", "K_KP6", "d", "D", "в", "В", "pad_dpright_press"]):
                    tokens.add("right")
                if renpy.map_event(ev, ["K_b", "b", "B", "и", "И", "pad_b_press"]):
                    tokens.add("b")
                if renpy.map_event(ev, ["K_a", "a", "A", "ф", "Ф", "pad_a_press"]):
                    tokens.add("a")
            except Exception:
                pass

            if not tokens:
                _konami_state["step"] = 0
                _konami_state["last_time"] = now
                return None

            sequence = ["up", "up", "down", "down", "left", "right", "left", "right", "b", "a"]
            expected = sequence[_konami_state["step"]]

            if expected in tokens:
                _konami_state["step"] += 1
                _konami_state["last_time"] = now
                if _konami_state["step"] >= len(sequence):
                    _konami_state["step"] = 0
                    execute_konami_code()
                    raise renpy.IgnoreEvent()
            else:
                if "up" in tokens:
                    _konami_state["step"] = 2 if _konami_state["step"] >= 2 else 1
                else:
                    _konami_state["step"] = 0
                _konami_state["last_time"] = now

            return None


################################################################################
## Динамический фон Главного меню (8 этапов сюжета + параллакс + эффекты)
################################################################################

screen main_menu_background():

    on "show" action [Function(play_main_menu_music), Function(check_midnight_shift)]
    on "replace" action [Function(play_main_menu_music), Function(check_midnight_shift)]

    # Фон с параллаксом
    if persistent.disable_gpu_animations:
        add "main_menu_bg_dynamic"
    else:
        add "main_menu_bg_dynamic":
            at mouse_parallax(30)

        # Мерцание голубого свечения у корней и глади воды (background-1)
        if getattr(persistent, "main_menu_level", 0) <= 0:
            add "gui/main_menu/bg1_blue_glow.png":
                at mouse_parallax(30), bg1_blue_glow_pulse

    # Динамическая анимация сакуры и атмосферные эффекты
    if not persistent.disable_gpu_animations:
        if not should_use_winter_menu_bg():
            if getattr(persistent, "main_menu_level", 0) in (1, 2, 3, 4):
                use main_menu_solar_flare

            if persistent.main_menu_level == 3:
                use sakura_menu_breeze
            elif persistent.main_menu_level == 4:
                use sakura_menu_storm

        if persistent.main_menu_level == 6:
            add "fire_embers_particles"

        if should_show_winter_atmosphere():
            use winter_menu_atmosphere

    # Мягкая кинематографичная виньетка
    add "gui/main_menu/vignette.png" alpha 0.38


################################################################################
## Главное меню — Левый сумеречный сайдбар + крутящаяся гортензия (AoCF)
################################################################################

transform main_menu_logo_tf:
    zoom 0.68
    subpixel True

transform main_menu_logo_hover_tf:
    zoom 0.70
    subpixel True

screen main_menu():
    tag menu
    zorder 10

    use main_menu_background

    # Слушатель секретного кода Конами
    add KonamiCodeListener()

    # Анимация раскрытия главного меню через вихрь сакуры
    if getattr(persistent, "_sakura_wipe_active", False):
        $ persistent._sakura_wipe_active = False
        use sakura_wipe_out_screen

    # Модульные оверлеи модов (Mod API Hooks)
    if renpy.has_screen("mod_main_menu_overlays"):
        use mod_main_menu_overlays

    $ _has_continue = bool(renpy.newest_slot())
    python:
        try:
            _unread_count = get_unread_count()
        except Exception:
            _unread_count = 0

    # ==========================================================================
    # ЛЕВЫЙ СУМЕРЕЧНЫЙ САЙДБАР (освобождает дерево в центре и всю анимацию)
    # ==========================================================================
    fixed:
        xpos 0
        ypos 0
        xsize 680
        ysize 1080

        # Плавная горизонтальная сумеречная вуаль
        add "gui/theme/sidebar_veil.png":
            xsize 680
            ysize 1080

        # Угловая веточка голубых гортензий в верхнем левом углу
        add "gui/theme/hydrangea_corner_tl.png":
            xpos -18
            ypos -18
            xysize (200, 200)
            fit "contain"
            alpha 0.85

        # Деликатная вертикальная ледяная линия-отбивка
        add "gui/theme/sidebar_vline.png":
            xpos 468
            yalign 0.5
            xsize 4
            ysize 960

        # Логотип игры в верхней части сайдбара (кликабелен для ачивки dont_touch_logo)
        # Позиция (xpos=235, xanchor=0.5, ypos=38, zoom=0.68) синхронизирована с launch_logic.rpy
        imagebutton:
            idle At("main_menu_logo", main_menu_logo_tf)
            hover At("main_menu_logo", main_menu_logo_hover_tf)
            xpos 235
            xanchor 0.5
            ypos 38
            yanchor 0.0
            action Function(add_achievement_progress, "dont_touch_logo", 1)
            hover_sound UI_SFX_CARD_HOVER
            activate_sound UI_SFX_CARD_CLICK

        # Декоративный разделитель под логотипом
        add "gui/theme/divider_line.png":
            xpos 56
            ypos 256
            xsize 356
            ysize 3

        # Прямой вертикальный список навигации с крутящимся цветком гортензии слева
        vbox:
            xpos 36
            ypos 282
            xsize 404
            spacing 8

            if _has_continue:
                use hydrangea_nav_item(_("Продолжить"), Continue(), is_primary=True)

            use hydrangea_nav_item(_("Новая игра"), DiamondStart(), is_primary=(not _has_continue))
            use hydrangea_nav_item(_("Загрузить"), ShowMenu("load"))
            use hydrangea_nav_item(_("Выбор глав"), ShowMenu("book_recollection_hub", initial_tab="chapters", _transition=diamond_wipe))

            if renpy.has_screen("book_recollection_hub") or renpy.has_screen("memory_recollection"):
                use hydrangea_nav_item(_("Воспоминания"), ShowMenu("book_recollection_hub", initial_tab="gallery", _transition=diamond_wipe))

            use hydrangea_nav_item(_("Настройки"), ShowMenu("settings_menu"))
            use hydrangea_nav_item(_("Об игре"), ShowMenu("about_menu"))

            null height 10

            add "gui/theme/divider_line.png":
                xsize 280
                ysize 2
                xoffset 22
                alpha 0.55

            null height 6

            use hydrangea_nav_item(_("Выход"), Quit(confirm=True), sfx_activate=UI_SFX_DANGER)

        # Подпись в самом низу сайдбара
        text "SEMITONE RESONANCE":
            substitute False
            xpos 56
            ypos 1030
            font UI_FONT_MEDIUM
            size 15
            color "#8aa8ce99"

    # ==========================================================================
    # ПРАВЫЙ НИЖНИЙ УГОЛ: Блок утилит (Уведомления, Достижения, Моды + Версия)
    # ==========================================================================
    hbox:
        align (0.975, 0.962)
        spacing 14

        # Уведомления (с ярким контрастным бейджем непрочитанных)
        $ _notif_tip = (__("Уведомления ({0} новых)").format(_unread_count) if _unread_count > 0 else _("Центр уведомлений"))
        use ui_utility_icon_btn("gui/icons/ic_bell.png", ShowMenu("notification_center"), _notif_tip, badge_count=_unread_count)

        # Достижения (быстрый доступ)
        if renpy.has_screen("achievements_screen"):
            use ui_utility_icon_btn("gui/icons/ic_trophy.png", ShowMenu("achievements_screen"), _("Достижения"))

        # Менеджер модов (показывается, когда включён коммьюнити контент)
        if getattr(persistent, "community_content_enabled", False):
            use ui_utility_icon_btn("gui/icons/ic_puzzle.png", ShowMenu("mod_manager_screen"), _("Менеджер модов"))

        # Аккуратная стеклянная плашка версии
        frame:
            background UI_FRAME_CARD_IDLE
            padding (16, 12)
            yalign 0.5
            text "v[config.version]":
                font UI_FONT_MEDIUM
                size 18
                color UI_TEXT_SECONDARY
                yalign 0.5
