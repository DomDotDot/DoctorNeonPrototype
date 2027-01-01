################################################################################
## Unified Settings System (Doctor Neon Prototype)
## Сквозное переключение вкладок: Экран, Текст, Звук, Доступность, Язык, Данные
################################################################################

default persistent.dialogue_font_size_level = None
default persistent.dialogue_font_family = "default"
default persistent.textbox_opacity = 1.0
default persistent.slow_punctuation = True
default persistent.reduce_flashes = False
default persistent.reduce_screen_shake = False
default persistent.show_quick_menu = True
default persistent.auto_highlight_enabled = True
default persistent.show_tooltips = True
default persistent.autosave_enabled = True
default persistent.auto_check_updates = True
default persistent.confirm_quick_load = True
default persistent.window_resolution_preset = None

init -1 python:
    import time
    import os
    import sys
    import subprocess

    SETTINGS_TABS = ["display", "text", "sound", "content", "language", "data"]

    # Баланс громкости по умолчанию (синхронизирован с game/options.rpy и sound-channels.rpy)
    AUDIO_DEFAULT_VOLUMES = {
        "main": 1.0,
        "music": 0.5,
        "sfx": 0.5,
        "ambient": 0.5,
        "voice": 0.5,
        "menu_sfx": 0.8,
    }

    # 4 фиксированных пресета размера текста диалогов:
    # (размер реплик персонажей, размер narrator, межстрочный интервал, размер в превью)
    DIALOGUE_FONT_PRESETS = (
        (28, 24, 0, 18),
        (33, 28, 0, 22),
        (40, 35, 2, 26),
        (48, 43, 4, 31),
    )

    WINDOW_RES_PRESETS = (
        (1280, 720),
        (1600, 900),
        (1920, 1080),
    )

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

    # --------------------------------------------------------------------------
    # Типографика и диалоговое окно
    # --------------------------------------------------------------------------

    def get_dialogue_font_size_level():
        lvl = getattr(persistent, "dialogue_font_size_level", None)
        if lvl is None:
            lvl = 3 if getattr(persistent, "font_size_large", False) else 1
        try:
            lvl = int(round(lvl))
        except Exception:
            lvl = 1
        return max(0, min(len(DIALOGUE_FONT_PRESETS) - 1, lvl))

    def set_dialogue_font_size_level(level):
        lvl = max(0, min(len(DIALOGUE_FONT_PRESETS) - 1, int(round(level))))
        persistent.dialogue_font_size_level = lvl
        # Обратная совместимость со старым флагом и внешними модами
        persistent.font_size_large = (lvl >= 2)
        renpy.save_persistent()
        restart_text_preview()

    def get_dialogue_font_preset(level=None):
        if level is None:
            level = get_dialogue_font_size_level()
        idx = max(0, min(len(DIALOGUE_FONT_PRESETS) - 1, int(level)))
        return DIALOGUE_FONT_PRESETS[idx]

    def get_dialogue_font_preset_label(level=None):
        if level is None:
            level = get_dialogue_font_size_level()
        labels = (
            __("Компактный"),
            __("Обычный"),
            __("Крупный"),
            __("Макс."),
        )
        idx = max(0, min(len(labels) - 1, int(level)))
        return labels[idx]

    def get_dialogue_font_family():
        fam = getattr(persistent, "dialogue_font_family", "default")
        if fam not in ("default", "readable", "book"):
            return "default"
        return fam

    def set_dialogue_font_family(family):
        if family not in ("default", "readable", "book"):
            family = "default"
        persistent.dialogue_font_family = family
        renpy.save_persistent()
        restart_text_preview()

    def get_dialogue_font_path(family=None):
        fam = family if family is not None else get_dialogue_font_family()
        if fam == "readable":
            return UI_FONT_BODY
        elif fam == "book":
            return UI_FONT_DISPLAY
        return UI_FONT_DIALOGUE

    def get_textbox_opacity():
        try:
            val = float(getattr(persistent, "textbox_opacity", 1.0))
        except Exception:
            val = 1.0
        return max(0.5, min(1.0, round(val, 2)))

    def set_textbox_opacity(opacity):
        try:
            val = float(opacity)
        except Exception:
            val = 1.0
        persistent.textbox_opacity = max(0.5, min(1.0, round(val, 2)))
        renpy.save_persistent()
        renpy.restart_interaction()

    class DialogueFontSizeValue(BarValue):
        """Дискретный 4-ступенчатый ползунок размера текста диалогов (0..3)."""
        def __init__(self):
            self.adjustment = None

        def changed(self, value):
            lvl = max(0, min(len(DIALOGUE_FONT_PRESETS) - 1, int(round(value))))
            prev = get_dialogue_font_size_level()
            if lvl != prev:
                set_dialogue_font_size_level(lvl)
                if hasattr(store, "ui_sfx_play"):
                    ui_sfx_play("quick_click")
            elif self.adjustment is not None and self.adjustment.value != lvl:
                self.adjustment.value = lvl
                renpy.restart_interaction()

        def get_adjustment(self):
            cur = get_dialogue_font_size_level()
            self.adjustment = ui.adjustment(
                range=len(DIALOGUE_FONT_PRESETS) - 1,
                value=cur,
                step=1,
                force_step=True,
                changed=self.changed,
                adjustable=True,
            )
            return self.adjustment

        def get_style(self):
            return "twilight_slider_bar", "vslider"

    class TextboxOpacityValue(BarValue):
        """Ползунок непрозрачности подложки диалогового окна (50%..100%, шаг 5%)."""
        def __init__(self):
            self.adjustment = None

        def changed(self, value):
            step_idx = max(0, min(10, int(round(value))))
            new_op = round(0.5 + step_idx * 0.05, 2)
            prev = get_textbox_opacity()
            if abs(new_op - prev) >= 0.01:
                set_textbox_opacity(new_op)
                if hasattr(store, "ui_sfx_slider_tick"):
                    ui_sfx_slider_tick(step_idx / 10.0)

        def get_adjustment(self):
            cur = get_textbox_opacity()
            step_idx = max(0, min(10, int(round((cur - 0.5) / 0.05))))
            self.adjustment = ui.adjustment(
                range=10,
                value=step_idx,
                step=1,
                force_step=True,
                changed=self.changed,
                adjustable=True,
            )
            return self.adjustment

        def get_style(self):
            return "twilight_slider_bar", "vslider"

    # --------------------------------------------------------------------------
    # Живой предпросмотр текста (учитывает CPS, паузы пунктуации, шрифт, размер)
    # --------------------------------------------------------------------------

    preview_text_start_time = time.time()
    preview_text_last_cps = -1
    preview_text_last_punct = None

    def restart_text_preview():
        store.preview_text_start_time = time.time()
        renpy.restart_interaction()

    def _compute_preview_chars(sample, elapsed, cps, use_punct):
        if cps <= 0:
            return len(sample)
        char_dt = 1.0 / max(1, cps)
        t = 0.0
        n = len(sample)
        for idx in range(n):
            t += char_dt
            if use_punct:
                ch = sample[idx]
                nxt = sample[idx + 1] if (idx + 1) < n else " "
                if ch in ".?!" and (nxt == " " or idx + 1 == n):
                    t += 0.35
                elif ch in ",:;—" and nxt == " ":
                    t += 0.22
            if elapsed < t:
                return idx
        return n

    def text_preview_dynamic(st, at):
        cps = int(getattr(preferences, "text_cps", 0))
        use_punct = bool(getattr(persistent, "slow_punctuation", True))
        sample = str(__("Привет. Это Доктор Неон, и вы играете в Semitone Resonance — игру от DomDot."))

        font_path = get_dialogue_font_path()
        preview_size = get_dialogue_font_preset()[3]

        last_cps = getattr(store, "preview_text_last_cps", -1)
        last_punct = getattr(store, "preview_text_last_punct", None)
        if cps != last_cps or use_punct != last_punct:
            store.preview_text_last_cps = cps
            store.preview_text_last_punct = use_punct
            store.preview_text_start_time = time.time()

        text_kwargs = {
            "font": font_path,
            "size": preview_size,
            "color": UI_TEXT_PRIMARY,
            "outlines": [(1, "#060e1fbb", 0, 1)],
        }

        if cps <= 0:
            return Text(sample, **text_kwargs), None

        now = time.time()
        start = getattr(store, "preview_text_start_time", now)
        elapsed = max(0.0, now - start)

        chars = _compute_preview_chars(sample, elapsed, cps, use_punct)
        if chars < len(sample):
            partial = sample[:chars] + " |"
            delay = min(0.04, 1.0 / max(1, cps))
            return Text(partial, **text_kwargs), delay
        else:
            return Text(sample, **text_kwargs), None

    # --------------------------------------------------------------------------
    # Режим экрана, восстановление Borderless и пресеты разрешения окна
    # --------------------------------------------------------------------------

    def _get_sdl_window_and_lib():
        if renpy.variant("web"):
            return None, None
        try:
            import ctypes
            win_ptr = renpy.get_sdl_window_pointer()
            lib_path = os.path.join(config.renpy_base, "lib", "py3-windows-x86_64", "librenpython.dll")
            if not os.path.exists(lib_path):
                lib_path = os.path.join(os.path.dirname(sys.executable), "librenpython.dll")
            if win_ptr and os.path.exists(lib_path):
                lib = ctypes.cdll.LoadLibrary(lib_path)
                lib.SDL_SetWindowBordered.argtypes = [ctypes.c_void_p, ctypes.c_int]
                lib.SDL_SetWindowFullscreen.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
                lib.SDL_SetWindowPosition.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
                lib.SDL_SetWindowSize.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
                return win_ptr, lib
        except Exception:
            pass
        return None, None

    def get_game_display_mode():
        saved = getattr(persistent, "custom_display_mode", None)
        if saved in ("window", "borderless", "fullscreen"):
            return saved
        if getattr(_preferences, "fullscreen", False):
            return "fullscreen"
        return "window"

    def set_game_display_mode(mode, save=True):
        win_ptr, lib = _get_sdl_window_and_lib()

        if mode == "fullscreen":
            persistent.custom_display_mode = "fullscreen"
            if win_ptr and lib:
                try:
                    lib.SDL_SetWindowFullscreen(win_ptr, 0)
                    lib.SDL_SetWindowBordered(win_ptr, 1)
                except Exception:
                    pass
            renpy.run(Preference("display", "fullscreen"))
            if save:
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
            if save:
                renpy.save_persistent()

        else:  # "window"
            persistent.custom_display_mode = "window"
            if win_ptr and lib:
                try:
                    lib.SDL_SetWindowFullscreen(win_ptr, 0)
                    lib.SDL_SetWindowBordered(win_ptr, 1)
                except Exception:
                    pass
            renpy.run(Preference("display", "window"))
            preset = getattr(persistent, "window_resolution_preset", None)
            if isinstance(preset, (tuple, list)) and len(preset) == 2 and not renpy.variant("web"):
                try:
                    renpy.set_physical_size((int(preset[0]), int(preset[1])))
                except Exception:
                    pass
            if save:
                renpy.save_persistent()

        renpy.restart_interaction()

    def apply_saved_display_mode():
        """Восстанавливает режим «Без рамок» и размер окна при запуске игры."""
        if renpy.variant("web"):
            return
        saved = getattr(persistent, "custom_display_mode", None)
        if saved == "borderless":
            set_game_display_mode("borderless", save=False)
        elif saved == "window":
            preset = getattr(persistent, "window_resolution_preset", None)
            if isinstance(preset, (tuple, list)) and len(preset) == 2 and not getattr(_preferences, "fullscreen", False):
                try:
                    renpy.set_physical_size((int(preset[0]), int(preset[1])))
                except Exception:
                    pass

    def get_current_window_resolution_preset():
        if get_game_display_mode() != "window":
            return None
        try:
            phys = renpy.get_physical_size()
            if phys and len(phys) == 2:
                for w, h in WINDOW_RES_PRESETS:
                    if abs(phys[0] - w) <= 16 and abs(phys[1] - h) <= 16:
                        return (w, h)
        except Exception:
            pass
        preset = getattr(persistent, "window_resolution_preset", None)
        if isinstance(preset, (tuple, list)) and len(preset) == 2:
            return (int(preset[0]), int(preset[1]))
        return None

    def set_window_resolution_preset(w, h):
        if renpy.variant("web"):
            return
        persistent.window_resolution_preset = (int(w), int(h))
        if get_game_display_mode() != "window":
            set_game_display_mode("window", save=False)
        try:
            renpy.set_physical_size((int(w), int(h)))
        except Exception:
            pass
        renpy.save_persistent()
        renpy.restart_interaction()

    # --------------------------------------------------------------------------
    # Аудио-хелперы
    # --------------------------------------------------------------------------

    def is_all_audio_muted():
        try:
            if _preferences.get_mute("main"):
                return True
            return bool(
                _preferences.get_mute("music")
                and _preferences.get_mute("sfx")
                and _preferences.get_mute("ambient")
                and _preferences.get_mute("voice")
                and _preferences.get_mute("menu_sfx")
            )
        except Exception:
            return bool(_preferences.get_mute("music") and _preferences.get_mute("sfx"))

    def reset_single_mixer(mixer_name):
        default_vol = AUDIO_DEFAULT_VOLUMES.get(mixer_name, 0.5)
        try:
            _preferences.set_volume(mixer_name, default_vol)
            _preferences.set_mute(mixer_name, False)
        except Exception:
            pass
        renpy.restart_interaction()

    def reset_audio_mixer_defaults():
        for mixer_name, default_vol in AUDIO_DEFAULT_VOLUMES.items():
            try:
                _preferences.set_volume(mixer_name, default_vol)
                _preferences.set_mute(mixer_name, False)
            except Exception:
                pass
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

    # --------------------------------------------------------------------------
    # Системные QoL-хелперы (автосохранения, папка сохранений)
    # --------------------------------------------------------------------------

    def apply_autosave_preference():
        config.has_autosave = bool(getattr(persistent, "autosave_enabled", True))

    def toggle_autosave_enabled():
        persistent.autosave_enabled = not bool(getattr(persistent, "autosave_enabled", True))
        apply_autosave_preference()
        renpy.save_persistent()
        renpy.restart_interaction()

    def open_saves_directory():
        if renpy.variant("web"):
            renpy.notify(_("Недоступно в веб-версии."))
            return

        target_dir = None
        if config.savedir and os.path.isdir(config.savedir):
            target_dir = config.savedir
        elif config.gamedir:
            local_saves = os.path.join(config.gamedir, "saves")
            if os.path.isdir(local_saves):
                target_dir = local_saves
            elif config.savedir:
                try:
                    os.makedirs(config.savedir, exist_ok=True)
                    target_dir = config.savedir
                except Exception:
                    target_dir = None

        if not target_dir or not os.path.isdir(target_dir):
            renpy.notify(_("Папка сохранений ещё не создана."))
            return

        try:
            if sys.platform.startswith("win"):
                os.startfile(os.path.normpath(target_dir))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", target_dir])
            else:
                subprocess.Popen(["xdg-open", target_dir])
        except Exception:
            renpy.notify(_("Не удалось открыть папку сохранений."))

init 5 python:
    # Миграция устаревшего флага крупного шрифта и синхронизация автосохранений при запуске
    if getattr(persistent, "dialogue_font_size_level", None) is None:
        persistent.dialogue_font_size_level = 3 if getattr(persistent, "font_size_large", False) else 1
    apply_autosave_preference()


################################################################################
## Главный экран настроек со сквозными вкладками и быстрым доступом
################################################################################

default _settings_active_tab = "display"

screen settings_menu(current_tab="display", return_screen=None):
    tag menu
    zorder 25
    modal True

    on "show" action [Function(ui_sfx_play, "panel_open"), SetVariable("_settings_active_tab", current_tab)]
    on "replace" action SetVariable("_settings_active_tab", current_tab)

    $ active_tab = _settings_active_tab if _settings_active_tab in SETTINGS_TABS else "display"
    $ _back_action = ShowMenu(return_screen) if return_screen else Return()

    use ui_menu_backdrop(dim_alpha=0.64)

    # Горячие клавиши навигации: Q / E (и рус. Й / У) переключение разделов, ESC возврат
    key "K_q" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
    key "q" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
    key "Q" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
    key "й" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
    key "Й" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
    key "K_e" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
    key "e" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
    key "E" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
    key "у" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
    key "У" action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), _back_action]

    use global_tooltip_display

    fixed:
        align (0.5, 0.5)
        xsize 1400
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная панель (внутри только вкладки и контент)
        fixed:
            xpos 0
            ypos 0
            xsize 1400
            ysize 854

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                fixed:
                    xfill True
                    yfill True

                    # Шапка: Сквозные 6 вкладок с линейными иконками
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        hbox:
                            xfill True
                            yalign 0.5

                            hbox:
                                xalign 0.5
                                yalign 0.5
                                spacing 8

                                button:
                                    style "settings_tab_nav_arrow"
                                    action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_prev_settings_tab(active_tab))]
                                    tooltip _("Предыдущий раздел (Q)")
                                    hbox:
                                        align (0.5, 0.5)
                                        spacing 4
                                        add "gui/icons/ic_left.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                                        text "Q" style "settings_tab_nav_arrow_text"

                                use ui_tab_icon_btn("gui/icons/ic_display.png", _("Экран"), (active_tab == "display"), SetVariable("_settings_active_tab", "display"), btn_width=165)
                                use ui_tab_icon_btn("gui/icons/ic_text.png", _("Текст"), (active_tab == "text"), SetVariable("_settings_active_tab", "text"), btn_width=165)
                                use ui_tab_icon_btn("gui/icons/ic_sound.png", _("Звук"), (active_tab == "sound"), SetVariable("_settings_active_tab", "sound"), btn_width=165)
                                use ui_tab_icon_btn("gui/icons/ic_accessibility.png", _("Доступность"), (active_tab == "content"), SetVariable("_settings_active_tab", "content"), btn_width=225)
                                use ui_tab_icon_btn("gui/icons/ic_globe.png", _("Язык"), (active_tab == "language"), SetVariable("_settings_active_tab", "language"), btn_width=170)
                                use ui_tab_icon_btn("gui/icons/ic_database.png", _("Данные"), (active_tab == "data"), SetVariable("_settings_active_tab", "data"), btn_width=170)

                                button:
                                    style "settings_tab_nav_arrow"
                                    action [Function(ui_sfx_play, "tab"), SetVariable("_settings_active_tab", get_next_settings_tab(active_tab))]
                                    tooltip _("Следующий раздел (E)")
                                    hbox:
                                        align (0.5, 0.5)
                                        spacing 4
                                        text "E" style "settings_tab_nav_arrow_text"
                                        add "gui/icons/ic_right.png" at ui_icon_tf(16, UI_ACCENT_ICE)

                        use ui_section_divider()

                    # Контентная область активного раздела (строго внутри рамки)
                    fixed:
                        xpos 0
                        ypos 76
                        xfill True
                        ysize 726

                        if active_tab == "display":
                            use settings_tab_display
                        elif active_tab == "text":
                            use settings_tab_text
                        elif active_tab == "sound":
                            use settings_tab_sound
                        elif active_tab == "content":
                            use settings_tab_content
                        elif active_tab == "language":
                            use settings_tab_language(viewport_height=588)
                        elif active_tab == "data":
                            use settings_tab_data

            use ui_panel_hydrangeas(tl_size=135, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1400
            ysize 48

            text _("ESC — Выйти  •  Q / E — Переключение вкладок"):
                style "twilight_footer_hint_text"
                yalign 0.5

            textbutton _("Назад"):
                action _back_action
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5


################################################################################
## Обратная совместимость для старых вызовов саб-меню
################################################################################

screen graphics_settings_screen():
    tag menu
    on "show" action [Function(ui_sfx_play, "panel_open"), SetVariable("_settings_active_tab", "display")]
    on "replace" action SetVariable("_settings_active_tab", "display")
    use settings_menu(current_tab="display")

screen text_settings_screen():
    tag menu
    on "show" action [Function(ui_sfx_play, "panel_open"), SetVariable("_settings_active_tab", "text")]
    on "replace" action SetVariable("_settings_active_tab", "text")
    use settings_menu(current_tab="text")

screen sound_settings_screen():
    tag menu
    on "show" action [Function(ui_sfx_play, "panel_open"), SetVariable("_settings_active_tab", "sound")]
    on "replace" action SetVariable("_settings_active_tab", "sound")
    use settings_menu(current_tab="sound")
