################################################################################
## Раздел 1: Экран, Производительность и HUD (Display & UI) — «Сумеречная гортензия»
################################################################################

screen settings_tab_display():
    $ cur_disp_mode = get_game_display_mode()
    $ cur_res_preset = get_current_window_resolution_preset()
    $ cur_fps = getattr(_preferences, "gl_framerate", None)
    $ cur_powersave = getattr(_preferences, "gl_powersave", "auto")

    viewport:
        mousewheel True
        draggable True
        scrollbars "vertical"
        xfill True
        yfill True
        side_spacing 14

        vbox:
            spacing 16
            xfill True

            # Верхняя информационная строка
            frame:
                style "twilight_card"
                padding (22, 14)

                hbox:
                    spacing 16
                    yalign 0.5
                    xfill True

                    add "gui/icons/ic_display.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Настройки экрана, производительности и интерфейса") style "twilight_card_title" size 22
                        text _("Режим и размер окна, частота кадров, шейдеры и отображение элементов HUD.") style "twilight_card_desc"

                    frame:
                        xalign 1.0
                        yalign 0.5
                        background Solid(UI_STATUS_INFO_BG)
                        padding (14, 6)
                        if cur_disp_mode == "fullscreen":
                            text _("Полный экран") font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                        elif cur_disp_mode == "borderless":
                            text _("Без рамок") font UI_FONT_BOLD size 17 color UI_STATUS_OK
                        else:
                            text _("Оконный режим") font UI_FONT_BOLD size 17 color UI_TEXT_PRIMARY

            # Две сбалансированные колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Окно + Производительность и графика
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    # Карточка 1: Режим окна и разрешение
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Режим экрана") style "twilight_section_title"
                                text _("Формат окна игры") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            hbox:
                                spacing 10
                                xfill True

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "window")
                                    action Function(set_game_display_mode, "window")
                                    text _("Оконный") style "twilight_chip_text"

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "borderless")
                                    action Function(set_game_display_mode, "borderless")
                                    text _("Без рамок") style "twilight_chip_text"

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "fullscreen")
                                    action Function(set_game_display_mode, "fullscreen")
                                    text _("Полный") style "twilight_chip_text"

                            if not renpy.variant("web"):
                                use ui_section_divider()

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Размер окна") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    text (_("Пресет 16:9") if cur_disp_mode == "window" else _("Доступно в оконном режиме")):
                                        style "twilight_hint_text"
                                        xalign 1.0
                                        yalign 0.5

                                hbox:
                                    spacing 10
                                    xfill True

                                    for _rw, _rh in WINDOW_RES_PRESETS:
                                        button:
                                            xsize 190
                                            ysize 44
                                            style "twilight_chip_btn"
                                            sensitive (cur_disp_mode == "window")
                                            selected (cur_disp_mode == "window" and cur_res_preset == (_rw, _rh))
                                            action Function(set_window_resolution_preset, _rw, _rh)
                                            tooltip (__("Установить размер окна {0}×{1}").format(_rw, _rh))
                                            text "{0}×{1}".format(_rw, _rh) style "twilight_chip_text" size 18

                                $ is_restore_pos = bool(getattr(_preferences, "restore_window_position", True))
                                use ui_toggle_row(
                                    _("Запоминать положение окна"),
                                    is_restore_pos,
                                    Preference("restore window position", "toggle"),
                                    desc_text=_("Восстанавливать позицию окна игры при следующем запуске."),
                                    active_tone="ice"
                                )

                    # Карточка 2: Производительность и графика
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Производительность и графика") style "twilight_section_title"
                                text _("Рендеринг и FPS") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            $ is_gpu_on = not bool(getattr(persistent, "disable_gpu_animations", False))
                            use ui_toggle_row(
                                _("GPU-анимации и шейдеры"),
                                is_gpu_on,
                                [ToggleField(persistent, "disable_gpu_animations"), Function(renpy.save_persistent)],
                                desc_text=_("Параллакс, частицы сакуры, вращение цветков и VHS-шейдер."),
                                tooltip_text=_("Отключите на слабых системах для снижения нагрузки на GPU.")
                            )

                            vbox:
                                spacing 6
                                xfill True
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Ограничение FPS") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    text _("Частота кадров") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                hbox:
                                    spacing 10
                                    xfill True

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_fps is None)
                                        action Preference("gl framerate", None)
                                        tooltip _("Синхронизировать частоту кадров с экраном")
                                        text _("Экран") style "twilight_chip_text" size 18

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_fps == 60)
                                        action Preference("gl framerate", 60)
                                        tooltip _("Ограничить частоту до 60 кадров/с")
                                        text "60 FPS" style "twilight_chip_text" size 18

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_fps == 30)
                                        action Preference("gl framerate", 30)
                                        tooltip _("Ограничить частоту до 30 кадров/с для экономии ресурсов")
                                        text "30 FPS" style "twilight_chip_text" size 18

                            vbox:
                                spacing 6
                                xfill True
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Энергосбережение") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    text _("Снижение FPS в покое") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                hbox:
                                    spacing 10
                                    xfill True

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_powersave == "auto")
                                        action Preference("gl powersave", "auto")
                                        tooltip _("Автоматически экономить заряд на ноутбуках и мобильных устройствах")
                                        text _("Авто") style "twilight_chip_text" size 18

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_powersave is True)
                                        action Preference("gl powersave", True)
                                        tooltip _("Всегда снижать частоту кадров при статичной картинке")
                                        text _("Вкл") style "twilight_chip_text" size 18

                                    button:
                                        xsize 190
                                        ysize 44
                                        style "twilight_chip_btn"
                                        selected (cur_powersave is False)
                                        action Preference("gl powersave", False)
                                        tooltip _("Всегда поддерживать полную частоту обновления")
                                        text _("Выкл") style "twilight_chip_text" size 18

                            if not renpy.variant("web"):
                                button:
                                    xfill True
                                    ysize 44
                                    style "twilight_mini_btn"
                                    action Preference("renderer menu")
                                    tooltip _("Открыть системное меню выбора графического API Ren'Py (OpenGL / DirectX)")
                                    text _("Выбор графического рендера Ren'Py") style "twilight_mini_btn_text" size 18

                # --------------------------------------------------------------
                # ПРАВАЯ КОЛОНКА: Оформление и интерфейс (HUD)
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Оформление и интерфейс (HUD)") style "twilight_section_title"
                                text _("Визуал и панели") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            $ is_seasonal_on = bool(getattr(persistent, "seasonal_events_enabled", True))
                            use ui_toggle_row(
                                _("Ивентовые оформления"),
                                is_seasonal_on,
                                [ToggleField(persistent, "seasonal_events_enabled"), Function(renpy.save_persistent)],
                                desc_text=_("Сезонные зимние и новогодние фоны, логотип и атмосферные эффекты в меню."),
                                tooltip_text=_("Отключите, чтобы всегда видеть стандартное сюжетное оформление главного меню."),
                                active_tone="ice"
                            )

                            $ is_custom_cursor_on = bool(getattr(persistent, "custom_cursor_enabled", True))
                            use ui_toggle_row(
                                _("Кастомный курсор"),
                                is_custom_cursor_on,
                                [ToggleField(persistent, "custom_cursor_enabled"), Function(renpy.save_persistent)],
                                desc_text=_("Интерактивный стеклянный курсор с откликом клика, рукой-указателем и режимом пропуска."),
                                tooltip_text=_("Отключите, чтобы использовать стандартный системный курсор ОС."),
                                active_tone="ice"
                            )

                            $ is_quick_menu_on = bool(getattr(persistent, "show_quick_menu", True))
                            use ui_toggle_row(
                                _("Быстрая панель в диалоге"),
                                is_quick_menu_on,
                                [ToggleField(persistent, "show_quick_menu"), Function(renpy.save_persistent)],
                                desc_text=_("Показывать нижнюю полосу быстрых иконок (история, пропуск, авто, сейв)."),
                                tooltip_text=_("Отключите для более чистого кадра во время чтения диалогов."),
                                active_tone="ice"
                            )

                            $ is_auto_hl_on = bool(getattr(persistent, "auto_highlight_enabled", True))
                            use ui_toggle_row(
                                _("Автоподсветка говорящего спрайта"),
                                is_auto_hl_on,
                                [ToggleField(persistent, "auto_highlight_enabled"), Function(renpy.save_persistent)],
                                desc_text=_("Плавно затемнять спрайты персонажей, которые не говорят в текущий момент."),
                                tooltip_text=_("Отключите, чтобы все персонажи на экране всегда оставались одинаково яркими."),
                                active_tone="ice"
                            )

                            $ is_tooltips_on = bool(getattr(persistent, "show_tooltips", True))
                            use ui_toggle_row(
                                _("Всплывающие подсказки"),
                                is_tooltips_on,
                                [ToggleField(persistent, "show_tooltips"), Function(renpy.save_persistent)],
                                desc_text=_("Отображать текстовые подсказки при наведении курсора на кнопки интерфейса."),
                                active_tone="ice"
                            )

                            $ is_hide_ach = bool(getattr(persistent, "hide_achievement_notifications", False))
                            use ui_toggle_row(
                                _("Скрывать всплывающие ачивки"),
                                is_hide_ach,
                                [ToggleField(persistent, "hide_achievement_notifications"), Function(renpy.save_persistent)],
                                desc_text=_("Отключает тост-уведомления о достижениях во время чтения."),
                                on_label=_("СКРЫТЫ"),
                                off_label=_("ВИДНЫ"),
                                active_tone="warn"
                            )
