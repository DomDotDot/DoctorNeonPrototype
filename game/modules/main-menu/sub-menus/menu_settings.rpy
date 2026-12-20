################################################################################
## Unified Settings System (Doctor Neon Prototype)
## Сквозное переключение вкладок: Экран, Звук, Доступность, Язык, Данные + DLC/Моды
################################################################################

init -1 python:
    import time
    import os
    import sys

    SETTINGS_TABS = ["display", "sound", "content", "language", "data"]

    def get_prev_settings_tab(cur):
        if cur not in SETTINGS_TABS:
            return SETTINGS_TABS[0]
        idx = SETTINGS_TABS.index(cur)
        return SETTINGS_TABS[(idx - 1) % len(SETTINGS_TABS)]

    def get_next_settings_tab(cur):
        if cur not in SETTINGS_TABS:
            return SETTINGS_TABS[0]
        idx = SETTINGS_TABS.index(cur)
        return SETTINGS_TABS[(idx + 1) % len(SETTINGS_TABS)]

    preview_text_start_time = time.time()
    preview_text_last_cps = -1

    def restart_text_preview():
        store.preview_text_start_time = time.time()
        renpy.restart_interaction()

    def text_preview_dynamic(st, at):
        cps = int(getattr(preferences, "text_cps", 0))
        sample = str(_("Привет. Это Доктор Неон и вы играете в Semitone Resonance - игру от DomDot."))

        last_cps = getattr(store, "preview_text_last_cps", -1)
        if cps != last_cps:
            store.preview_text_last_cps = cps
            store.preview_text_start_time = time.time()

        if cps <= 0:
            return Text(sample, font=UI_FONT_DIALOGUE, size=22, color=UI_TEXT_PRIMARY), None

        now = time.time()
        start = getattr(store, "preview_text_start_time", now)
        elapsed = now - start
        if elapsed < 0:
            elapsed = 0.0

        chars = int(elapsed * cps)
        if chars < len(sample):
            partial = sample[:chars] + " |"
            delay = min(0.04, 1.0 / max(1, cps))
            return Text(partial, font=UI_FONT_DIALOGUE, size=22, color=UI_TEXT_PRIMARY), delay
        else:
            return Text(sample, font=UI_FONT_DIALOGUE, size=22, color=UI_TEXT_PRIMARY), None

    def get_game_display_mode():
        saved = getattr(persistent, "custom_display_mode", None)
        if saved in ("window", "borderless", "fullscreen"):
            return saved
        if getattr(_preferences, "fullscreen", False):
            return "fullscreen"
        return "window"

    def set_game_display_mode(mode):
        lib = None
        win_ptr = None
        try:
            import ctypes
            win_ptr = renpy.get_sdl_window_pointer()
            lib_path = os.path.join(config.renpy_base, "lib", "py3-windows-x86_64", "librenpython.dll")
            if not os.path.exists(lib_path):
                lib_path = os.path.join(os.path.dirname(sys.executable), "librenpython.dll")
            if os.path.exists(lib_path):
                lib = ctypes.cdll.LoadLibrary(lib_path)
                lib.SDL_SetWindowBordered.argtypes = [ctypes.c_void_p, ctypes.c_int]
                lib.SDL_SetWindowFullscreen.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
                lib.SDL_SetWindowPosition.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
                lib.SDL_SetWindowSize.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        except Exception:
            lib = None
            win_ptr = None

        if mode == "fullscreen":
            persistent.custom_display_mode = "fullscreen"
            if win_ptr and lib:
                try:
                    lib.SDL_SetWindowFullscreen(win_ptr, 0)
                    lib.SDL_SetWindowBordered(win_ptr, 1)
                except Exception:
                    pass
            renpy.run(Preference("display", "fullscreen"))
            renpy.save_persistent()

        elif mode == "borderless":
            persistent.custom_display_mode = "borderless"
            if getattr(_preferences, "fullscreen", False):
                renpy.run(Preference("display", "window"))
            if win_ptr and lib:
                try:
                    lib.SDL_SetWindowFullscreen(win_ptr, 0x00001001)
                except Exception:
                    try:
                        import ctypes
                        lib.SDL_SetWindowBordered(win_ptr, 0)
                        class SDL_Rect(ctypes.Structure):
                            _fields_ = [('x', ctypes.c_int), ('y', ctypes.c_int), ('w', ctypes.c_int), ('h', ctypes.c_int)]
                        rect = SDL_Rect()
                        lib.SDL_GetDisplayBounds(0, ctypes.byref(rect))
                        lib.SDL_SetWindowPosition(win_ptr, rect.x, rect.y)
                        lib.SDL_SetWindowSize(win_ptr, rect.w, rect.h)
                        renpy.set_physical_size((rect.w, rect.h))
                    except Exception:
                        pass
            renpy.save_persistent()

        else: # "window"
            persistent.custom_display_mode = "window"
            if win_ptr and lib:
                try:
                    lib.SDL_SetWindowFullscreen(win_ptr, 0)
                    lib.SDL_SetWindowBordered(win_ptr, 1)
                except Exception:
                    pass
            renpy.run(Preference("display", "window"))
            renpy.save_persistent()

        renpy.restart_interaction()

    def get_playing_track_info():
        track = renpy.music.get_playing(channel="music")
        if not track:
            return None, None

        clean = str(track)
        if clean.startswith("<"):
            idx = clean.find(">")
            if idx != -1:
                clean = clean[idx+1:]

        filename = os.path.basename(clean.replace("\\", "/"))
        return filename, clean

    def toggle_main_menu_music():
        cur = getattr(persistent, "main_menu_music_enabled", True)
        new_val = not cur
        persistent.main_menu_music_enabled = new_val
        renpy.save_persistent()

        if getattr(store, "main_menu", False):
            if not new_val:
                renpy.music.stop(channel="music", fadeout=0.8)
            else:
                if hasattr(store, "play_main_menu_music"):
                    store.play_main_menu_music()
        renpy.restart_interaction()

    def toggle_sensitive_mode_with_check():
        persistent.sensitive_mode = not getattr(persistent, "sensitive_mode", False)
        renpy.save_persistent()
        renpy.restart_interaction()

    def toggle_ai_sensitive_with_check():
        persistent.ai_sensitive_mode = not getattr(persistent, "ai_sensitive_mode", False)
        renpy.save_persistent()
        renpy.restart_interaction()

    def get_music_sample():
        return getattr(store, "sample_music", "audio/music/BGM/Commuting.opus")

    def get_sound_sample():
        if hasattr(store, "sample_sound"):
            return store.sample_sound
        try:
            return config.sample_sound
        except Exception:
            return "audio/sfx/sound_sample.opus"

    def get_voice_sample():
        if hasattr(store, "sample_voice"):
            return store.sample_voice
        try:
            return config.sample_voice
        except Exception:
            return "audio/voice/voice_sample.ogg"


################################################################################
## Главный экран настроек со сквозными вкладками и быстрым доступом
################################################################################

screen settings_menu(current_tab="display"):
    tag menu
    zorder 25
    modal True

    on "show" action Function(ui_sfx_play, "panel_open")
    default active_tab = current_tab

    use ui_menu_backdrop(dim_alpha=0.64)

    # Горячие клавиши навигации: Q / E переключение разделов, ESC возврат
    key "K_q" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_prev_settings_tab(active_tab))]
    key "q" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_prev_settings_tab(active_tab))]
    key "Q" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_prev_settings_tab(active_tab))]
    key "K_e" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_next_settings_tab(active_tab))]
    key "e" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_next_settings_tab(active_tab))]
    key "E" action [Function(ui_sfx_play, "tab"), SetScreenVariable("active_tab", get_next_settings_tab(active_tab))]
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Return()]

    use global_tooltip_display

    fixed:
        align (0.5, 0.5)
        xsize 1400
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (42, 28)

            vbox:
                spacing 16
                xfill True
                yfill True

                # -------------------------------------------------------------
                # Шапка: Название + Сквозные вкладки с линейными иконками
                # -------------------------------------------------------------
                hbox:
                    xfill True
                    yalign 0.5

                    hbox:
                        xalign 0.5
                        yalign 0.5
                        spacing 8

                        button:
                            style "settings_tab_nav_arrow"
                            action SetScreenVariable("active_tab", get_prev_settings_tab(active_tab))
                            tooltip _("Предыдущий раздел (Q)")
                            hbox:
                                align (0.5, 0.5)
                                spacing 4
                                add "gui/icons/ic_left.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                                text "Q" style "settings_tab_nav_arrow_text"

                        use ui_tab_icon_btn("gui/icons/ic_display.png", _("Экран и текст"), (active_tab == "display"), SetScreenVariable("active_tab", "display"), btn_width=225)
                        use ui_tab_icon_btn("gui/icons/ic_sound.png", _("Звук"), (active_tab == "sound"), SetScreenVariable("active_tab", "sound"), btn_width=175)
                        use ui_tab_icon_btn("gui/icons/ic_accessibility.png", _("Доступность"), (active_tab == "content"), SetScreenVariable("active_tab", "content"), btn_width=220)
                        use ui_tab_icon_btn("gui/icons/ic_globe.png", _("Язык"), (active_tab == "language"), SetScreenVariable("active_tab", "language"), btn_width=175)
                        use ui_tab_icon_btn("gui/icons/ic_database.png", _("Данные"), (active_tab == "data"), SetScreenVariable("active_tab", "data"), btn_width=185)

                        button:
                            style "settings_tab_nav_arrow"
                            action SetScreenVariable("active_tab", get_next_settings_tab(active_tab))
                            tooltip _("Следующий раздел (E)")
                            hbox:
                                align (0.5, 0.5)
                                spacing 4
                                text "E" style "settings_tab_nav_arrow_text"
                                add "gui/icons/ic_right.png" at ui_icon_tf(16, UI_ACCENT_ICE)

                use ui_section_divider()

                # -------------------------------------------------------------
                # Контентная область активного раздела
                # -------------------------------------------------------------
                fixed:
                    xfill True
                    yfill True

                    if active_tab == "display":
                        use settings_tab_display
                    elif active_tab == "sound":
                        use settings_tab_sound
                    elif active_tab == "content":
                        use settings_tab_content
                    elif active_tab == "language":
                        use settings_tab_language
                    elif active_tab == "data":
                        use settings_tab_data

                use ui_section_divider()

                # -------------------------------------------------------------
                # Нижняя строка состояния и кнопка «Назад»
                # -------------------------------------------------------------
                hbox:
                    xfill True
                    yalign 0.5

                    text _("ESC — Выйти  •  Q / E — Переключение вкладок"):
                        style "twilight_hint_text"
                        yalign 0.5

                    textbutton _("Назад"):
                        action Return()
                        style "twilight_button_secondary"
                        xsize 190
                        ysize 44
                        xalign 1.0

        use ui_panel_hydrangeas(tl_size=150, br_size=115)


################################################################################
## Обратная совместимость для старых вызовов саб-меню
################################################################################

screen graphics_settings_screen():
    use settings_menu(current_tab="display")

screen sound_settings_screen():
    use settings_menu(current_tab="sound")
