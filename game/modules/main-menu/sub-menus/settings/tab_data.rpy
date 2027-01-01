################################################################################
## Раздел 5: Управление данными (Data Management) — «Сумеречная гортензия»
################################################################################

screen settings_tab_data():
    viewport:
        mousewheel True
        draggable True
        scrollbars "vertical"
        xfill True
        yfill True
        side_spacing 14

        vbox:
            spacing 14
            xfill True

            # Верхняя плашка
            frame:
                style "twilight_card"
                padding (22, 14)

                hbox:
                    spacing 16
                    yalign 0.5
                    xfill True

                    add "gui/icons/ic_database.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Управление данными, прогрессом и сохранениями") style "twilight_card_title" size 22
                        text _("Сброс параметров, очистка сохранений, обнуление прогресса и инструменты отладки.") style "twilight_card_desc"

            # --- СЕКЦИЯ: СИСТЕМА И СОХРАНЕНИЯ ---
            text _("Система и сохранения") style "twilight_section_title"

            frame:
                style "twilight_card"
                vbox:
                    spacing 12
                    xfill True

                    $ is_autosave_on = bool(getattr(persistent, "autosave_enabled", True))
                    use ui_toggle_row(
                        _("Автосохранения"),
                        is_autosave_on,
                        Function(toggle_autosave_enabled),
                        desc_text=_("Автоматически сохранять прогресс при выборах и ключевых переходах."),
                        active_tone="ok"
                    )

                    if not renpy.variant("web"):
                        $ is_auto_upd_on = bool(getattr(persistent, "auto_check_updates", True))
                        use ui_toggle_row(
                            _("Автопроверка обновлений при запуске"),
                            is_auto_upd_on,
                            [ToggleField(persistent, "auto_check_updates"), Function(renpy.save_persistent)],
                            desc_text=_("Проверять выход новых версий игры при старте (требуется интернет)."),
                            active_tone="ice"
                        )

                    $ is_confirm_qload = bool(getattr(persistent, "confirm_quick_load", True))
                    use ui_toggle_row(
                        _("Подтверждение быстрой загрузки"),
                        is_confirm_qload,
                        [ToggleField(persistent, "confirm_quick_load"), Function(renpy.save_persistent)],
                        desc_text=_("Запрашивать подтверждение перед загрузкой быстрого сохранения."),
                        active_tone="ice"
                    )

            if not renpy.variant("web"):
                frame:
                    style "twilight_card"
                    hbox:
                        yalign 0.5
                        xfill True
                        spacing 20

                        vbox:
                            yalign 0.5
                            spacing 3
                            text _("Папка сохранений") style "danger_title_text"
                            text _("Открыть директорию с файлами сохранений на диске для резервного копирования.") style "danger_desc_text"

                        button:
                            style "twilight_button_secondary"
                            padding (18, 10)
                            action Function(open_saves_directory)
                            tooltip _("Открыть папку сохранений в проводнике")
                            hbox:
                                spacing 8
                                yalign 0.5
                                add "gui/icons/ic_folder.png" at ui_icon_interactive(20)
                                text _("Открыть папку") style "twilight_button_secondary_text"

            null height 4

            # --- СЕКЦИЯ: ОБЩИЕ НАСТРОЙКИ ---
            text _("Общие настройки") style "twilight_section_title"

            frame:
                style "twilight_card"
                hbox:
                    yalign 0.5
                    xfill True
                    spacing 20

                    vbox:
                        yalign 0.5
                        spacing 3
                        text _("Сброс настроек") style "danger_title_text"
                        text _("Вернуть параметры экрана, текста, звука, доступности и HUD к значениям по умолчанию (язык, фильтры 18+/ИИ, моды и прогресс сохранятся).") style "danger_desc_text"

                    textbutton _("Сбросить"):
                        style "neutral_button"
                        text_style "twilight_button_secondary_text"
                        action Confirm(_("Сбросить настройки экрана, текста, звука и доступности к значениям по умолчанию?\nЯзык, фильтры контента, моды и прогресс не будут затронуты."), yes=Function(reset_preferences_to_default))

            null height 6

            # --- СЕКЦИЯ: ОПАСНАЯ ЗОНА ---
            text _("Опасная зона") font UI_FONT_BOLD size 20 color UI_STATUS_DANGER

            frame:
                style "twilight_card_danger"
                hbox:
                    yalign 0.5
                    xfill True
                    spacing 20

                    vbox:
                        yalign 0.5
                        spacing 3
                        text _("Сбросить прогресс сюжета") style "danger_title_text" color "#ffe4e6"
                        text _("Закроет все открытые главы и вернёт главное меню в исходное состояние.") style "danger_desc_text"

                    textbutton _("Сбросить"):
                        style "danger_button"
                        action Confirm(_("Вы уверены? Это действие обнулит сюжетный прогресс."), yes=Function(hard_reset_progress))

            frame:
                style "twilight_card_danger"
                hbox:
                    yalign 0.5
                    xfill True
                    spacing 20

                    vbox:
                        yalign 0.5
                        spacing 3
                        text _("Удалить ВСЕ сохранения") style "danger_title_text" color "#ffe4e6"
                        text _("Безвозвратно удаляет абсолютно все файлы сохранений с диска.") style "danger_desc_text"

                    textbutton _("Удалить всё"):
                        style "danger_button"
                        action Confirm(_("Это действие нельзя отменить. Удалить ВСЕ сохранения?"), yes=Function(delete_all_saves))

            frame:
                style "twilight_card_danger"
                hbox:
                    yalign 0.5
                    xfill True
                    spacing 20

                    vbox:
                        yalign 0.5
                        spacing 3
                        text _("Сбросить все достижения") style "danger_title_text" color "#ffe4e6"
                        text _("Обнуляет список всех полученных игровых достижений.") style "danger_desc_text"

                    textbutton _("Сбросить"):
                        style "danger_button"
                        action Confirm(_("Обнулить все открытые достижения?"), yes=Function(reset_all_achievements))

            # --- СЕКЦИЯ: РАЗБЛОКИРОВКА КОНТЕНТА (ЧИТЫ / ТЕСТЫ) ---
            if config.developer or getattr(persistent, "cheats_unlocked", False) or has_achievement("konami_code"):
                null height 6
                text _("Разблокировка контента (Чит-коды / Тестирование)") font UI_FONT_BOLD size 20 color UI_STATUS_OK

                frame:
                    style "twilight_card_ok"
                    hbox:
                        yalign 0.5
                        xfill True
                        spacing 20

                        vbox:
                            yalign 0.5
                            spacing 3
                            text _("Разблокировать сюжетный контент") style "danger_title_text" color "#d1fae5"
                            text _("Открывает все главы, музыку, воспоминания и фоны главного меню.") style "danger_desc_text"

                        textbutton _("Открыть всё"):
                            style "safe_button"
                            text_style "twilight_button_ok_text"
                            action Confirm(_("Открыть весь сюжетный контент и главы?"), yes=Function(unlock_everything))

                frame:
                    style "twilight_card_ok"
                    hbox:
                        yalign 0.5
                        xfill True
                        spacing 20

                        vbox:
                            yalign 0.5
                            spacing 3
                            text _("Разблокировать всех персонажей") style "danger_title_text" color "#d1fae5"
                            text _("Открывает полные досье всех персонажей в Глоссарии.") style "danger_desc_text"

                        textbutton _("Открыть всех"):
                            style "safe_button"
                            text_style "twilight_button_ok_text"
                            action Confirm(_("Открыть всех персонажей в Глоссарий?"), yes=Function(unlock_all_chars_full))

                frame:
                    style "twilight_card_ok"
                    hbox:
                        yalign 0.5
                        xfill True
                        spacing 20

                        vbox:
                            yalign 0.5
                            spacing 3
                            text _("Разблокировать все достижения") style "danger_title_text" color "#d1fae5"
                            text _("Мгновенно выдаёт все достижения новеллы.") style "danger_desc_text"

                        textbutton _("Открыть ачивки"):
                            style "safe_button"
                            text_style "twilight_button_ok_text"
                            action Confirm(_("Разблокировать все достижения?"), yes=Function(unlock_all_achievements))

                if is_console_unlocked():
                    frame:
                        style "twilight_card_ok"
                        hbox:
                            yalign 0.5
                            xfill True
                            spacing 20

                            vbox:
                                yalign 0.5
                                spacing 3
                                text _("Консоль Ren'Py (Shift+O)") style "danger_title_text" color "#d1fae5"
                                text _("Открывает встроенную консоль для ввода команд и выражений Python (разблокировано кодом Konami).") style "danger_desc_text"

                            textbutton _("Открыть консоль"):
                                style "safe_button"
                                text_style "twilight_button_ok_text"
                                action [Function(sync_konami_console_access), _console.enter]

            # --- СЕКЦИЯ: ОТЛАДКА СЕЗОННЫХ ИВЕНТОВ (ТОЛЬКО DEVELOPER) ---
            if config.developer:
                null height 6
                text _("Отладка сезонных ивентов (Developer)") font UI_FONT_BOLD size 20 color UI_ACCENT_ICE

                $ _dev_season_override = getattr(persistent, "_dev_seasonal_override", None)
                $ _cur_season_active = get_active_seasonal_event()
                frame:
                    style "twilight_card"
                    vbox:
                        spacing 12
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            vbox:
                                yalign 0.5
                                spacing 3
                                text _("Предпросмотр сезонного оформления") style "danger_title_text"
                                text _("Переопределяет календарную дату для проверки зимней и новогодней тем в любой месяц.") style "danger_desc_text"

                            frame:
                                xalign 1.0
                                yalign 0.5
                                background Solid(UI_STATUS_INFO_BG)
                                padding (14, 6)
                                if _cur_season_active == "newyear":
                                    text _("Активно: Новый год") font UI_FONT_BOLD size 17 color UI_STATUS_WARN
                                elif _cur_season_active == "winter":
                                    text _("Активно: Зима") font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                                else:
                                    text _("Активно: Обычный") font UI_FONT_BOLD size 17 color UI_TEXT_MUTED

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 220
                                ysize 46
                                style "twilight_chip_btn"
                                selected (_dev_season_override is None)
                                action Function(set_dev_seasonal_override, None)
                                text _("Авто (календарь)") style "twilight_chip_text"

                            button:
                                xsize 200
                                ysize 46
                                style "twilight_chip_btn"
                                selected (_dev_season_override == "off")
                                action Function(set_dev_seasonal_override, "off")
                                text _("Обычный") style "twilight_chip_text"

                            button:
                                xsize 200
                                ysize 46
                                style "twilight_chip_btn"
                                selected (_dev_season_override == "winter")
                                action Function(set_dev_seasonal_override, "winter")
                                text _("Зима") style "twilight_chip_text"

                            button:
                                xsize 220
                                ysize 46
                                style "twilight_chip_btn"
                                selected (_dev_season_override == "newyear")
                                action Function(set_dev_seasonal_override, "newyear")
                                text _("Новый год") style "twilight_chip_text"

                frame:
                    style "twilight_card"
                    vbox:
                        spacing 12
                        xfill True

                        vbox:
                            spacing 3
                            text _("Тест экрана главы (chapter_screen)") style "danger_title_text"
                            text _("Безопасный предпросмотр обновлённого титра главы и живой водной волны в разных цветовых темах.") style "danger_desc_text"

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 190
                                ysize 46
                                style "twilight_chip_btn"
                                action Show(
                                    "chapter_screen",
                                    chapter_text=_("Глава 4.5"),
                                    title_text=_("Из Изгнанницы В Созвездие"),
                                    subtitle_text=_("Акт I — Сумеречная гортензия"),
                                    theme="twilight",
                                    preview_mode=True
                                )
                                text _("Сумерки") style "twilight_chip_text"

                            button:
                                xsize 190
                                ysize 46
                                style "twilight_chip_btn"
                                action Show(
                                    "chapter_screen",
                                    chapter_text=_("Глава 7"),
                                    title_text=_("Туман Войны"),
                                    theme="crimson",
                                    preview_mode=True
                                )
                                text _("Багровый") style "twilight_chip_text"

                            button:
                                xsize 190
                                ysize 46
                                style "twilight_chip_btn"
                                action Show(
                                    "chapter_screen",
                                    chapter_text=_("Конец Первого Тома"),
                                    title_text=_("Спасибо за игру!"),
                                    theme="amber",
                                    preview_mode=True
                                )
                                text _("Янтарь") style "twilight_chip_text"

                            button:
                                xsize 190
                                ysize 46
                                style "twilight_chip_btn"
                                action Show(
                                    "chapter_screen",
                                    chapter_text=_("Глава 9"),
                                    title_text=_("Резонирующий Диссонанс"),
                                    theme="violet",
                                    preview_mode=True
                                )
                                text _("Фиолет") style "twilight_chip_text"

                            button:
                                xsize 190
                                ysize 46
                                style "twilight_chip_btn"
                                action Show(
                                    "chapter_screen",
                                    chapter_text=_("Глава 5"),
                                    title_text=_("Предложение, от которого нельзя отказаться"),
                                    bg_color="#0e2624",
                                    preview_mode=True
                                )
                                text _("Свой HEX") style "twilight_chip_text"

                $ _cur_cursor_broken = is_cursor_shattered()
                frame:
                    style "twilight_card"
                    vbox:
                        spacing 12
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            vbox:
                                yalign 0.5
                                spacing 3
                                text _("Тест курсора (Developer)") style "danger_title_text"
                                text _("Проверка финальной анимации раскола стекла, восстановления и режима fast-forward (>>).") style "danger_desc_text"

                            frame:
                                xalign 1.0
                                yalign 0.5
                                background Solid(UI_STATUS_INFO_BG)
                                padding (14, 6)
                                if _cur_cursor_broken:
                                    text _("Курсор: Расколот") font UI_FONT_BOLD size 17 color UI_STATUS_WARN
                                else:
                                    text _("Курсор: Целый") font UI_FONT_BOLD size 17 color UI_ACCENT_ICE

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 260
                                ysize 46
                                style "twilight_chip_btn"
                                action Function(trigger_cursor_shatter, force_preview=True)
                                text _("Расколоть курсор") style "twilight_chip_text"

                            button:
                                xsize 250
                                ysize 46
                                style "twilight_chip_btn"
                                action Function(reset_cursor_shatter, dev_only=True)
                                text _("Восстановить целый") style "twilight_chip_text"

                            button:
                                xsize 280
                                ysize 46
                                style "twilight_chip_btn"
                                action Function(trigger_cursor_ff_preview, 2.5)
                                text _("Превью пропуска (>>)") style "twilight_chip_text"

                if renpy.has_screen("dev_minigame_launcher"):
                    frame:
                        style "twilight_card"
                        hbox:
                            xfill True
                            yalign 0.5
                            spacing 20

                            vbox:
                                yalign 0.5
                                spacing 3
                                text _("Песочница мини-игр (Developer)") style "danger_title_text"
                                text _("Изолированный запуск и переключение всех мини-игр без прохождения глав (хоткей: F9).") style "danger_desc_text"

                            button:
                                xsize 260
                                ysize 46
                                style "twilight_chip_btn"
                                action Show("dev_minigame_launcher")
                                text _("Открыть лаунчер") style "twilight_chip_text"

                frame:
                    style "twilight_card"
                    vbox:
                        spacing 12
                        xfill True

                        vbox:
                            spacing 3
                            text _("Тест системных окон (Developer)") style "danger_title_text"
                            text _("Быстрый предпросмотр переработанных системных окон Ren'Py и HUD-оверлеев в стиле «Сумеречная гортензия».") style "danger_desc_text"

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Preference("renderer menu")
                                text _("Выбор графики (Shift+G)") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Function(_sys_open_gamepad_hub)
                                text _("Хаб геймпада") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Preference("accessibility menu")
                                text _("Спецвозможности (Shift+A)") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action _console.enter
                                text _("Консоль (Shift+O)") style "twilight_chip_text" size 17

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Show("_developer")
                                text _("Меню разработчика") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action ToggleScreen("_performance")
                                text _("FPS HUD (Shift+P)") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Show("_performance_warning", problem="sw", allow_continue=True, url="https://renpy.org/doc/html/problems.html", preview_mode=True)
                                text _("Превью GPU-предупр.") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Show("_exception", preview_mode=True)
                                text _("Превью _exception") style "twilight_chip_text" size 17

                        hbox:
                            spacing 10
                            xfill True

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Show("_sys_heart_ctc_preview")
                                text _("Тест CTC сердец") style "twilight_chip_text" size 17

                            button:
                                xsize 295
                                ysize 44
                                style "twilight_chip_btn"
                                action Function(gameover_open_dev_preview, "death")
                                text _("Тест Game Over") style "twilight_chip_text" size 17
