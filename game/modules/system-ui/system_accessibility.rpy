################################################################################
## Semitone Resonance — Единый хаб специальных возможностей и TTS
## Переработка _accessibility, _accessibility_audio, _accessibility_text, _self_voicing
## Единая дизайн-система «Сумеречная гортензия»
################################################################################

init offset = 5

init 5 python:
    def sys_tts_get_voices_safe():
        try:
            voices = renpy.get_tts_voices()
            return list(voices) if voices else []
        except Exception:
            return []

    def sys_tts_parse_voice(raw_voice):
        """Разбирает имя голоса формата 'lang: Name' (Prism) или обычное имя ОС."""
        if not raw_voice:
            return "", __("Системный по умолчанию")
        s = str(raw_voice)
        if ":" in s:
            lang, _sep, name = s.partition(":")
            return lang.strip().upper(), name.strip()
        return "OS", s

    def sys_tts_speak_test(voice_override=None):
        """Озвучивает тестовую фразу с текущим или указанным голосом (даже если TTS выключен)."""
        phrase = str(__("Привет. Это проверка синтезатора речи в Semitone Resonance."))
        try:
            if voice_override:
                tagged = "{{voice={}}}{}".format(voice_override, phrase)
                renpy.display.tts.speak(tagged, translate=False, force=True)
            else:
                renpy.display.tts.speak(phrase, translate=False, force=True)
            sys_show_toast(_("Воспроизводится тестовая фраза TTS"), tone="info", duration=2.2)
        except Exception:
            sys_show_toast(_("Синтезатор речи недоступен на этой системе"), tone="warn")

    def sys_tts_stop():
        """Останавливает текущую озвучку TTS."""
        try:
            ptts = getattr(renpy.display.tts, "platform_tts", None)
            if ptts is not None and hasattr(ptts, "stop"):
                ptts.stop()
            elif ptts is not None and hasattr(ptts, "backend") and getattr(ptts, "backend", None) is not None:
                if hasattr(ptts.backend, "stop"):
                    ptts.backend.stop()
        except Exception:
            pass
        try:
            renpy.display.tts.tts_queue[:] = []
        except Exception:
            pass
        sys_play_sfx("back")
        sys_show_toast(_("Озвучивание остановлено"), tone="muted", duration=1.6)

    def sys_a11y_reset_tts_hotkey():
        """Штатный мгновенный сброс TTS по клавише R (сохраняет стандарт доступности Ren'Py)."""
        try:
            _preferences.set_volume("voice", 1.0)
        except Exception:
            pass
        _preferences.self_voicing_volume_drop = 0.5
        _preferences.tts_speed = 1.0
        _preferences.tts_voice = None
        _preferences.self_voicing = True
        renpy.save_persistent()
        try:
            renpy.display.tts.speak(_("Настройки озвучивания сброшены, синтезатор речи включён."), force=True)
        except Exception:
            pass
        sys_play_sfx("confirm")
        sys_show_toast(_("Параметры TTS сброшены, синтезатор речи включён"), tone="ok")
        renpy.restart_interaction()

    def sys_a11y_reset_all():
        """Полный сброс параметров доступности (TTS, шрифты, контраст, вспышки, тряска)."""
        _preferences.self_voicing = False
        _preferences.self_voicing_volume_drop = 0.5
        _preferences.tts_speed = 1.0
        _preferences.tts_voice = None
        _preferences.mono_audio = False
        _preferences.font_transform = None
        _preferences.high_contrast = False
        _preferences.font_size = 1.0
        _preferences.font_line_spacing = 1.0
        _preferences.font_kerning = 0.0
        persistent.reduce_flashes = False
        persistent.reduce_screen_shake = False
        renpy.save_persistent()
        try:
            renpy.display_reset()
        except Exception:
            pass
        sys_play_sfx("confirm")
        sys_show_toast(_("Все параметры доступности возвращены к стандартным"), tone="ok")
        renpy.restart_interaction()

    def sys_a11y_apply_preset(preset_id):
        """Применяет один из быстрых профилей доступности."""
        if preset_id == "standard":
            sys_a11y_reset_all()
            return
        elif preset_id == "reading":
            _preferences.high_contrast = True
            _preferences.font_size = 1.2
            _preferences.font_line_spacing = 1.15
            _preferences.font_kerning = 0.25
            persistent.reduce_flashes = True
            renpy.save_persistent()
            try:
                renpy.display_reset()
            except Exception:
                pass
            sys_play_sfx("confirm")
            sys_show_toast(_("Применён профиль «Комфортное чтение»"), tone="ok")
        elif preset_id == "tts":
            _preferences.self_voicing = True
            _preferences.self_voicing_volume_drop = 0.5
            _preferences.tts_speed = 1.0
            renpy.save_persistent()
            try:
                renpy.display.tts.speak(_("Включён профиль озвучивания интерфейса."), force=True)
            except Exception:
                pass
            sys_play_sfx("confirm")
            sys_show_toast(_("Применён профиль «Озвучивание (TTS)»"), tone="ok")
        elif preset_id == "gentle":
            persistent.reduce_flashes = True
            persistent.reduce_screen_shake = True
            persistent.disable_gpu_animations = True
            renpy.save_persistent()
            sys_play_sfx("confirm")
            sys_show_toast(_("Применён «Бережный режим» для глаз"), tone="ok")
        renpy.restart_interaction()

    def sys_a11y_mode_label(mode):
        if mode == "screenreader":
            return _("Скринридер")
        if mode is True:
            return _("Синтезатор речи (TTS)")
        if mode == "clipboard":
            return _("Буфер обмена")
        if mode == "debug":
            return _("Отладка озвучки")
        return _("Выключено")


# ==============================================================================
# ГЛАВНЫЙ ЭКРАН СПЕЦВОЗМОЖНОСТЕЙ (Shift+A / Настройки -> Доступность)
# ==============================================================================

screen _accessibility():
    layer config.interface_layer
    zorder 2000
    modal True

    default page = "audio"
    default _a11y_popup = None      # "voices" | "presets" | "reset_all"
    default _voice_search = ""

    on "show" action Function(sys_play_sfx, "panel_open")
    use sys_backdrop(dim_alpha=0.72)

    fixed:
        align (0.5, 0.5)
        xsize 1420
        ysize 920
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        fixed:
            xpos 0
            ypos 0
            xsize 1420
            ysize 854

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (40, 26)
                alt _("Меню специальных возможностей. Используйте стрелки для навигации и Enter для выбора. Нажмите R для сброса и включения синтезатора речи.")

                fixed:
                    xfill True
                    yfill True

                    # Шапка и вкладки
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 12

                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                hbox:
                                    spacing 12
                                    yalign 0.5
                                    add "gui/icons/ic_accessibility.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                                    text _("Спецвозможности и TTS"):
                                        style "twilight_title_text"
                                        size 32
                                        text_align 0.0

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 8

                                use ui_tab_icon_btn(
                                    "gui/icons/ic_sound.png",
                                    _("Озвучивание и аудио"),
                                    (page == "audio"),
                                    SetScreenVariable("page", "audio"),
                                    btn_width=270
                                )
                                use ui_tab_icon_btn(
                                    "gui/icons/ic_text.png",
                                    _("Текст и комфорт"),
                                    (page == "text"),
                                    SetScreenVariable("page", "text"),
                                    btn_width=230
                                )

                                button:
                                    style "twilight_mini_btn"
                                    ysize 48
                                    padding (14, 6)
                                    action SetScreenVariable("_a11y_popup", "presets")
                                    tooltip _("Применить готовый профиль доступности в один клик")
                                    alt _("Быстрые пресеты доступности")
                                    hbox:
                                        spacing 8
                                        yalign 0.5
                                        add "gui/icons/ic_settings.png" at ui_icon_interactive(18)
                                        text _("Пресеты") style "twilight_mini_btn_text" size 17

                        use ui_section_divider()

                    # Содержимое активной вкладки
                    viewport:
                        xpos 0
                        ypos 76
                        xfill True
                        ysize 724
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        side_spacing 12

                        vbox:
                            xfill True
                            spacing 14

                            if page == "audio":
                                use _accessibility_audio()
                            elif page == "text":
                                use _accessibility_text()

            use ui_panel_hydrangeas(tl_size=130, br_size=102)

        # Внешний футер
        hbox:
            xpos 0
            ypos 872
            xsize 1420
            ysize 48

            hbox:
                spacing 14
                yalign 0.5
                button:
                    style "twilight_mini_btn"
                    ysize 42
                    padding (14, 6)
                    action SetScreenVariable("_a11y_popup", "reset_all")
                    tooltip _("Вернуть все параметры TTS, типографики и комфорта к значениям по умолчанию")
                    alt _("Сбросить все параметры доступности")
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_reset.png" at ui_icon_interactive(17)
                        text _("Сбросить всё") style "twilight_mini_btn_text" size 17

                text _("R — Сбросить и включить TTS  •  Q / E — Вкладки  •  ESC — Закрыть"):
                    style "twilight_footer_hint_text"
                    size 16
                    yalign 0.5

            textbutton _("Закрыть"):
                style "twilight_button_secondary"
                xsize 180
                ysize 44
                xalign 1.0
                yalign 0.5
                alt _("Закрыть меню специальных возможностей")
                action [Function(sys_play_sfx, "panel_close"), Hide("_accessibility")]

    # ==========================================================================
    # ВСТРОЕННЫЕ POP-UP'Ы ХАБА ДОСТУПНОСТИ
    # ==========================================================================

    if _a11y_popup == "voices":
        $ _all_voices = sys_tts_get_voices_safe()
        $ _q_low = _voice_search.strip().lower()
        $ _filtered_voices = [v for v in _all_voices if (not _q_low) or (_q_low in v.lower())]
        $ _cur_tts_voice = getattr(_preferences, "tts_voice", None)

        use sys_modal_popup(
            _("Выбор системного голоса ОС"),
            icon="gui/icons/ic_sound.png",
            tone="info",
            width=920,
            height=680,
            close_action=SetScreenVariable("_a11y_popup", None),
            subtitle=__("Найдено голосов: {} (показано: {})").format(len(_all_voices), len(_filtered_voices))
        ):
            # Строка поиска голоса
            hbox:
                xfill True
                spacing 10
                yalign 0.5

                frame:
                    style "sys_terminal_inset"
                    xfill True
                    padding (14, 8)
                    hbox:
                        spacing 10
                        yalign 0.5
                        add "gui/icons/ic_search.png" at ui_icon_tf(18, UI_ACCENT_ICE)
                        input:
                            value ScreenVariableInputValue("_voice_search")
                            length 48
                            font UI_FONT_BODY
                            size 19
                            color UI_TEXT_PRIMARY
                            copypaste True

                if _voice_search:
                    textbutton _("Очистить"):
                        style "twilight_mini_btn"
                        ysize 42
                        action SetScreenVariable("_voice_search", "")

                textbutton _("Стоп"):
                    style "twilight_button_secondary"
                    xsize 110
                    ysize 42
                    action Function(sys_tts_stop)

            # Список голосов
            viewport:
                xfill True
                ysize 404
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_spacing 10

                vbox:
                    spacing 8
                    xfill True

                    # Системный по умолчанию
                    frame:
                        style "twilight_card"
                        padding (14, 10)
                        background (UI_FRAME_CARD_SEL if _cur_tts_voice is None else UI_FRAME_CARD_IDLE)
                        hbox:
                            xfill True
                            yalign 0.5
                            spacing 12
                            button:
                                style "empty"
                                xfill True
                                action [Preference("self voicing voice", None), Function(renpy.save_persistent), Function(sys_play_sfx, "click")]
                                hbox:
                                    spacing 12
                                    yalign 0.5
                                    use sys_status_pill(_("АВТО"), tone="info", text_size=13)
                                    text _("Системный голос по умолчанию"):
                                        font UI_FONT_SEMIBOLD
                                        size 18
                                        color (UI_ACCENT_ICE if _cur_tts_voice is None else UI_TEXT_PRIMARY)
                                        yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 36
                                action Function(sys_tts_speak_test, None)
                                tooltip _("Прослушать системный голос по умолчанию")
                                hbox:
                                    spacing 6
                                    yalign 0.5
                                    add "gui/icons/ic_play.png" at ui_icon_interactive(14)
                                    text _("Тест") style "twilight_mini_btn_text" size 15

                    if not _all_voices:
                        frame:
                            style "twilight_inset_frame"
                            xfill True
                            padding (20, 24)
                            text _("Операционная система не вернула список дополнительных голосов TTS. Будет использован стандартный голос ОС."):
                                font UI_FONT_BODY
                                size 17
                                color UI_TEXT_MUTED
                                text_align 0.5
                                xalign 0.5
                    elif not _filtered_voices:
                        frame:
                            style "twilight_inset_frame"
                            xfill True
                            padding (20, 24)
                            text _("По запросу «[_voice_search!q]» голоса не найдены."):
                                font UI_FONT_BODY
                                size 17
                                color UI_TEXT_MUTED
                                xalign 0.5
                    else:
                        for _raw_v in _filtered_voices:
                            $ _v_lang, _v_name = sys_tts_parse_voice(_raw_v)
                            $ _v_sel = (_cur_tts_voice == _raw_v)
                            frame:
                                style "twilight_card"
                                padding (14, 10)
                                background (UI_FRAME_CARD_SEL if _v_sel else UI_FRAME_CARD_IDLE)
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 12
                                    button:
                                        style "empty"
                                        xfill True
                                        action [Preference("self voicing voice", _raw_v), Function(renpy.save_persistent), Function(sys_play_sfx, "click")]
                                        hbox:
                                            spacing 12
                                            yalign 0.5
                                            use sys_status_pill(_v_lang, tone=("ok" if _v_sel else "muted"), text_size=13)
                                            text "[_v_name!q]":
                                                font (UI_FONT_BOLD if _v_sel else UI_FONT_MEDIUM)
                                                size 17
                                                color (UI_ACCENT_ICE if _v_sel else UI_TEXT_PRIMARY)
                                                yalign 0.5
                                    button:
                                        style "twilight_mini_btn"
                                        ysize 36
                                        action Function(sys_tts_speak_test, _raw_v)
                                        tooltip _("Прослушать этот голос")
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_play.png" at ui_icon_interactive(14)
                                            text _("Тест") style "twilight_mini_btn_text" size 15

            hbox:
                xalign 0.5
                textbutton _("Готово"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 44
                    action SetScreenVariable("_a11y_popup", None)

    elif _a11y_popup == "presets":
        use sys_modal_popup(
            _("Быстрые пресеты доступности"),
            icon="gui/icons/ic_settings.png",
            tone="info",
            width=840,
            height=580,
            close_action=SetScreenVariable("_a11y_popup", None),
            subtitle=_("Готовые комбинации параметров для разных сценариев чтения")
        ):
            vbox:
                spacing 10
                xfill True

                use _sys_a11y_preset_card(
                    "reading",
                    _("Комфортное чтение"),
                    _("Масштаб шрифта 120%, увеличенный интерлиньяж, высокий контраст и смягчение вспышек."),
                    "info"
                )
                use _sys_a11y_preset_card(
                    "tts",
                    _("Озвучивание интерфейса (TTS)"),
                    _("Включает синтезатор речи, плавное приглушение фоновой музыки (50%) и скорость 1.0×."),
                    "ok"
                )
                use _sys_a11y_preset_card(
                    "gentle",
                    _("Бережный режим для глаз"),
                    _("Отключает яркие вспышки, тряску камеры и фоновые GPU-анимации/шейдеры."),
                    "warn"
                )
                use _sys_a11y_preset_card(
                    "standard",
                    _("Стандартный (Сброс)"),
                    _("Возвращает все параметры TTS, типографики, контраста и фильтров движения по умолчанию."),
                    "muted"
                )

            hbox:
                xalign 0.5
                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 44
                    action SetScreenVariable("_a11y_popup", None)

    elif _a11y_popup == "reset_all":
        use sys_modal_popup(
            _("Сбросить все спецвозможности?"),
            icon="gui/icons/ic_reset.png",
            tone="warn",
            width=720,
            close_action=SetScreenVariable("_a11y_popup", None)
        ):
            text _("Будут сброшены режим TTS, голос, скорость речи, моно-аудио, переопределение шрифта, масштаб текста, кернинг, высокий контраст, а также фильтры вспышек и тряски."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 18
                textbutton _("Да, сбросить"):
                    style "twilight_button_ok"
                    xsize 220
                    ysize 48
                    action [Function(sys_a11y_reset_all), SetScreenVariable("_a11y_popup", None)]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 170
                    ysize 48
                    action SetScreenVariable("_a11y_popup", None)

    # Горячие клавиши активны только когда нет открытого pop-up'а (чтобы не мешать поиску голосов)
    if _a11y_popup is None:
        key "K_r" action Function(sys_a11y_reset_tts_hotkey)
        key "K_q" action [Function(sys_play_sfx, "tab"), SetScreenVariable("page", "text" if page == "audio" else "audio")]
        key "K_e" action [Function(sys_play_sfx, "tab"), SetScreenVariable("page", "text" if page == "audio" else "audio")]
        key "game_menu" action [Function(sys_play_sfx, "panel_close"), Hide("_accessibility")]

    use sys_tooltip_overlay
    use sys_inline_toast


screen _sys_a11y_preset_card(preset_id, title, desc, tone):
    $ _c_fg, _c_bg = sys_tone_colors(tone)
    button:
        style "twilight_chip_btn"
        xfill True
        padding (18, 14)
        action [Function(sys_a11y_apply_preset, preset_id), SetScreenVariable("_a11y_popup", None)]
        hbox:
            xfill True
            yalign 0.5
            spacing 14
            frame:
                xsize 4
                ysize 42
                yalign 0.5
                padding (0, 0)
                background Solid(_c_fg)
            vbox:
                xfill True
                yalign 0.5
                spacing 3
                text title font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                text desc font UI_FONT_BODY size 16 color UI_TEXT_MUTED
            text _("Применить") font UI_FONT_BOLD size 16 color _c_fg xalign 1.0 yalign 0.5


# ==============================================================================
# ВКЛАДКА 1: ОЗВУЧИВАНИЕ (TTS) И АУДИО (_accessibility_audio)
# ==============================================================================

screen _accessibility_audio():
    $ _sv_mode = getattr(_preferences, "self_voicing", False)
    $ _voice_vol_pct = int(round(_preferences.get_volume("voice") * 100.0))
    $ _drop_pct = int(round(float(getattr(_preferences, "self_voicing_volume_drop", 0.5)) * 100.0))
    $ _tts_spd = float(getattr(_preferences, "tts_speed", 1.0))
    $ _mono_on = bool(getattr(_preferences, "mono_audio", False))
    $ _cur_voice = getattr(_preferences, "tts_voice", None)
    $ _v_lang, _v_name = sys_tts_parse_voice(_cur_voice)

    hbox:
        spacing 20
        xfill True

        # Левая колонка: Режим озвучивания + Слайдеры громкости/скорости
        vbox:
            xsize 648
            spacing 14

            frame:
                style "twilight_card"
                vbox:
                    spacing 10
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text _("Режим озвучивания интерфейса") style "twilight_section_title"
                        use sys_status_pill(sys_a11y_mode_label(_sv_mode), tone=("ok" if _sv_mode else "muted"), text_size=14)

                    if renpy.variant("touch"):
                        frame:
                            style "twilight_inset_frame"
                            text _("На сенсорных экранах возможности встроенного синтезатора речи ограничены.") font UI_FONT_BODY size 16 color UI_STATUS_WARN

                    hbox:
                        spacing 8
                        xfill True
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (not _sv_mode)
                            action Preference("self voicing", "disable")
                            text _("Выкл") style "twilight_chip_text" size 17
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (_sv_mode is True)
                            action Preference("self voicing", "enable")
                            tooltip _("Встроенный синтезатор речи ОС (горячая клавиша V)")
                            text _("TTS (Речь)") style "twilight_chip_text" size 17
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (_sv_mode == "screenreader")
                            action Preference("screenreader voicing", "enable")
                            tooltip _("Передавать текст активному системному скринридеру (NVDA / JAWS / VoiceOver)")
                            text _("Скринридер") style "twilight_chip_text" size 17

                    hbox:
                        spacing 8
                        xfill True
                        button:
                            xsize 296
                            ysize 44
                            style "twilight_chip_btn"
                            selected (_sv_mode == "clipboard")
                            action Preference("clipboard voicing", "enable")
                            tooltip _("Автоматически копировать реплики и элементы интерфейса в буфер обмена (Shift+C)")
                            text _("Буфер обмена") style "twilight_chip_text" size 17
                        button:
                            xsize 296
                            ysize 44
                            style "twilight_chip_btn"
                            selected (_sv_mode == "debug")
                            action Preference("debug voicing", "enable")
                            tooltip _("Показывать на экране текст, который произнёс бы TTS (Alt+Shift+V)")
                            text _("Отладка озвучки") style "twilight_chip_text" size 17

            frame:
                style "twilight_card"
                vbox:
                    spacing 14
                    xfill True

                    text _("Тонкая настройка речи и баланса") style "twilight_section_title"

                    # Громкость голоса
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Громкость голоса (Voice)") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "[_voice_vol_pct]%" font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("voice volume") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить громкость голоса")
                                action Preference("voice volume", 1.0)
                                tooltip _("Сбросить на 100%")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

                    # Приглушение фона при TTS
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Приглушение фонового звука при TTS") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "[_drop_pct]%" font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("self voicing volume drop") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить приглушение фона при TTS")
                                action Preference("self voicing volume drop", 0.5)
                                tooltip _("Сбросить на 50%")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

                    # Скорость речи TTS
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Скорость синтезатора речи") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "[_tts_spd:.2f]×" font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("self voicing speed") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить скорость синтезатора речи")
                                action Preference("self voicing speed", 1.0)
                                tooltip _("Сбросить на 1.00×")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

        # Правая колонка: Голос ОС + Тест синтезатора + Моно-аудио
        vbox:
            xsize 648
            spacing 14

            frame:
                style "twilight_card"
                vbox:
                    spacing 12
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text _("Системный голос и проверка TTS") style "twilight_section_title"
                        if _v_lang:
                            use sys_status_pill(_v_lang, tone="info", text_size=13)

                    frame:
                        style "twilight_inset_frame"
                        xfill True
                        vbox:
                            spacing 4
                            text _("Текущий голос") font UI_FONT_BODY size 15 color UI_TEXT_MUTED
                            text "[_v_name!q]" font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY

                    button:
                        style "twilight_button"
                        xfill True
                        ysize 48
                        action SetScreenVariable("_a11y_popup", "voices")
                        tooltip _("Открыть каталог голосов ОС с поиском и мгновенным прослушиванием")
                        hbox:
                            align (0.5, 0.5)
                            spacing 10
                            add "gui/icons/ic_search.png" at ui_icon_tf(19, "#ffffff")
                            text __("Выбрать голос ОС ({})").format(len(sys_tts_get_voices_safe())) style "twilight_button_text" size 18

                    use ui_section_divider()

                    text _("Проверка звучания") font UI_FONT_MEDIUM size 17 color UI_TEXT_SECONDARY

                    hbox:
                        spacing 12
                        xfill True
                        button:
                            style "twilight_button_ok"
                            xsize 410
                            ysize 46
                            action Function(sys_tts_speak_test, None)
                            tooltip _("Озвучить тестовую реплику прямо сейчас с выбранным голосом и скоростью")
                            hbox:
                                align (0.5, 0.5)
                                spacing 10
                                add "gui/icons/ic_play.png" at ui_icon_tf(18, "#ecfdf5")
                                text _("Прослушать тестовую фразу") style "twilight_button_ok_text" size 18
                        button:
                            style "twilight_button_secondary"
                            xsize 174
                            ysize 46
                            action Function(sys_tts_stop)
                            tooltip _("Остановить воспроизведение речи")
                            hbox:
                                align (0.5, 0.5)
                                spacing 8
                                add "gui/icons/ic_stop.png" at ui_icon_interactive(17)
                                text _("Стоп") style "twilight_button_secondary_text" size 18

            frame:
                style "twilight_card"
                vbox:
                    spacing 12
                    xfill True
                    text _("Аудио-доступность") style "twilight_section_title"

                    use ui_toggle_row(
                        _("Моно-аудио (Mono Audio)"),
                        _mono_on,
                        Preference("mono audio", "toggle"),
                        desc_text=_("Объединяет левый и правый аудиоканалы в один для комфортного прослушивания в одном наушнике."),
                        active_tone="ice"
                    )

            frame:
                style "twilight_inset_frame"
                xfill True
                hbox:
                    spacing 12
                    yalign 0.5
                    add "gui/icons/ic_info.png" at ui_icon_tf(20, UI_ACCENT_ICE)
                    text _("Быстрое переключение озвучивания в любой момент игры: клавиша V (TTS) или Shift+C (Буфер обмена)."):
                        font UI_FONT_BODY
                        size 16
                        color UI_TEXT_SECONDARY


# ==============================================================================
# ВКЛАДКА 2: ТЕКСТ, ТИПОГРАФИКА И КОМФОРТ (_accessibility_text)
# ==============================================================================

screen _accessibility_text():
    $ _cur_ft = getattr(_preferences, "font_transform", None)
    $ _hc_on = bool(getattr(_preferences, "high_contrast", False))
    $ _f_size = float(getattr(_preferences, "font_size", 1.0))
    $ _f_line = float(getattr(_preferences, "font_line_spacing", 1.0))
    $ _f_kern = float(getattr(_preferences, "font_kerning", 0.0))
    $ _prev_px = max(14, min(34, int(round(20.0 * _f_size))))
    $ _prev_ls = max(-4, min(20, int(round((_f_line - 1.0) * 14.0))))

    hbox:
        spacing 20
        xfill True

        # Левая колонка: Шрифт + Контраст + Фильтры комфорта глаз
        vbox:
            xsize 648
            spacing 14

            frame:
                style "twilight_card"
                vbox:
                    spacing 10
                    xfill True

                    text _("Переопределение шрифта (Font Override)") style "twilight_section_title"

                    hbox:
                        spacing 8
                        xfill True
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (_cur_ft is None)
                            action Preference("font transform", None)
                            text _("По умолчанию") style "twilight_chip_text" size 16
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (_cur_ft == "dejavusans")
                            action Preference("font transform", "dejavusans")
                            tooltip _("Чёткий гротеск с полной поддержкой кириллицы и латиницы")
                            text "DejaVu Sans" style "twilight_chip_text" size 16
                        button:
                            xsize 194
                            ysize 46
                            style "twilight_chip_btn"
                            selected (_cur_ft == "opendyslexic")
                            action Preference("font transform", "opendyslexic")
                            tooltip _("Шрифт для людей с дислексией (поддерживает только латиницу)")
                            text "OpenDyslexic" style "twilight_chip_text" size 16

                    if _cur_ft == "opendyslexic":
                        text _("Примечание: OpenDyslexic в Ren'Py охватывает только латинские символы (для EN-US); кириллица остаётся на основном шрифте."):
                            font UI_FONT_BODY
                            size 15
                            color UI_STATUS_WARN

            frame:
                style "twilight_card"
                vbox:
                    spacing 10
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text _("Визуальный комфорт и контраст") style "twilight_section_title"
                        text _("Синхронизировано с Настройками") style "twilight_hint_text" size 15 xalign 1.0 yalign 0.5

                    use ui_toggle_row(
                        _("Высокий контраст текста"),
                        _hc_on,
                        Preference("high contrast text", "toggle"),
                        desc_text=_("Максимальная контрастность шрифта и тёмной подложки во всех окнах."),
                        active_tone="ice"
                    )

                    use ui_toggle_row(
                        _("Смягчить вспышки и мерцание"),
                        bool(getattr(persistent, "reduce_flashes", False)),
                        [ToggleField(persistent, "reduce_flashes"), Function(renpy.save_persistent)],
                        desc_text=_("Заменяет резкие белые вспышки и стробоскоп на мягкий переход."),
                        active_tone="ice"
                    )

                    use ui_toggle_row(
                        _("Отключить тряску и качку камеры"),
                        bool(getattr(persistent, "reduce_screen_shake", False)),
                        [ToggleField(persistent, "reduce_screen_shake"), Function(renpy.save_persistent)],
                        desc_text=_("Убирает тряску экрана, покачивание и эффекты турбулентности."),
                        active_tone="ice"
                    )

                    use ui_toggle_row(
                        _("Отключить GPU-анимации и шейдеры"),
                        bool(getattr(persistent, "disable_gpu_animations", False)),
                        [ToggleField(persistent, "disable_gpu_animations"), Function(renpy.save_persistent)],
                        desc_text=_("Убирает движение параллакса, частицы и вращение цветков."),
                        active_tone="warn"
                    )

        # Правая колонка: Слайдеры типографики + Живой предпросмотр
        vbox:
            xsize 648
            spacing 14

            frame:
                style "twilight_card"
                vbox:
                    spacing 14
                    xfill True

                    text _("Масштаб, интерлиньяж и кернинг") style "twilight_section_title"

                    # Масштаб шрифта
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Масштаб размера текста") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "{:.0f}%".format(_f_size * 100.0) font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("font size") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить размер текста")
                                action Preference("font size", 1.0)
                                tooltip _("Сбросить на 100%")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

                    # Межстрочный интервал
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Масштаб межстрочного интервала") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "{:.0f}%".format(_f_line * 100.0) font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("font line spacing") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить межстрочный интервал")
                                action Preference("font line spacing", 1.0)
                                tooltip _("Сбросить на 100%")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

                    # Кернинг
                    vbox:
                        spacing 6
                        xfill True
                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Межбуквенный интервал (Кернинг)") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                            text "{:+.1f} px".format(_f_kern) font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0
                        hbox:
                            spacing 10
                            xfill True
                            yalign 0.5
                            bar value Preference("font kerning") style "twilight_slider_bar" yalign 0.5
                            button:
                                style "twilight_mini_btn"
                                ysize 34
                                alt _("Сбросить кернинг")
                                action Preference("font kerning", 0.0)
                                tooltip _("Сбросить на 0.0 px")
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(15)

            # Живой предпросмотр типографики
            frame:
                style "twilight_card"
                vbox:
                    spacing 10
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text _("Живой предпросмотр читаемости") style "twilight_section_title"
                        if _hc_on:
                            use sys_status_pill(_("Высокий контраст"), tone="ok", text_size=13)

                    frame:
                        xfill True
                        yminimum 175
                        padding (20, 16)
                        background (Solid("#000000f5") if _hc_on else Solid("#0b162ee6"))
                        vbox:
                            spacing 8
                            xfill True
                            text _("Доктор Неон"):
                                font UI_FONT_DISPLAY_BOLD
                                size max(18, min(28, _prev_px + 2))
                                color ("#ffffff" if _hc_on else UI_ACCENT_ICE)
                                kerning _f_kern
                            text _("Свет сумеречной гортензии мягко ложится на стекло — так текст выглядит с текущими параметрами размера, интервала и контраста."):
                                font UI_FONT_BODY
                                size _prev_px
                                line_spacing _prev_ls
                                kerning _f_kern
                                color ("#ffffff" if _hc_on else UI_TEXT_PRIMARY)

                    text _("Экстремальные значения масштаба текста могут сдвигать элементы интерфейса — при необходимости верните их кнопками сброса."):
                        font UI_FONT_BODY
                        size 15
                        color UI_TEXT_MUTED


# ==============================================================================
# HUD-ИНДИКАТОР АКТИВНОГО ОЗВУЧИВАНИЯ (_self_voicing)
# ==============================================================================

screen _self_voicing():
    layer config.interface_layer
    zorder 1500

    $ _sv = getattr(_preferences, "self_voicing", False)
    if _sv:
        frame:
            style "sys_hud_capsule"
            xpos 18
            ypos 16
            xmaximum 780

            hbox:
                spacing 10
                yalign 0.5

                frame:
                    xsize 4
                    ysize 24
                    yalign 0.5
                    padding (0, 0)
                    background Solid(UI_STATUS_WARN if _sv == "debug" else UI_ACCENT_ICE)

                if _sv == "clipboard":
                    add "gui/icons/ic_copy.png" at ui_icon_tf(17, UI_ACCENT_ICE)
                    text _("Буфер обмена (Shift+C — выкл)") alt "" font UI_FONT_MEDIUM size 16 color UI_TEXT_PRIMARY yalign 0.5
                elif _sv == "screenreader":
                    add "gui/icons/ic_accessibility.png" at ui_icon_tf(17, UI_STATUS_OK)
                    text _("Скринридер активен (Shift+V — выкл)") alt "" font UI_FONT_MEDIUM size 16 color UI_TEXT_PRIMARY yalign 0.5
                elif _sv == "debug":
                    $ _dbg_last = str(getattr(renpy.display.tts, "last", "") or "—")
                    add "gui/icons/ic_bug.png" at ui_icon_tf(17, UI_STATUS_WARN)
                    text _("TTS Debug: «[_dbg_last!q]» (Alt+Shift+V)") alt "" font UI_FONT_MEDIUM size 16 color UI_STATUS_WARN yalign 0.5
                else:
                    add "gui/icons/ic_sound.png" at ui_icon_tf(17, UI_STATUS_OK)
                    text _("Озвучивание TTS активно (V — выкл)") alt "" font UI_FONT_MEDIUM size 16 color UI_TEXT_PRIMARY yalign 0.5

                button:
                    style "sys_hud_close_btn"
                    alt ""
                    action Preference("self voicing", "disable")
                    tooltip _("Отключить озвучивание")
                    add "gui/icons/ic_close.png" at ui_icon_interactive(12, idle_tint="#9ab8dc", hover_tint="#ffffff")
