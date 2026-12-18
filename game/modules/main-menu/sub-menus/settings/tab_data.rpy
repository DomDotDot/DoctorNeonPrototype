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
                        text _("Вернуть громкость, скорость текста и параметры пропуска к значениям по умолчанию.") style "danger_desc_text"

                    textbutton _("Сбросить"):
                        style "neutral_button"
                        text_style "twilight_button_secondary_text"
                        action Confirm(_("Сбросить все настройки звука и текста по умолчанию?"), yes=Function(reset_preferences_to_default))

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
            if config.developer or getattr(persistent, "cheats_unlocked", False):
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
