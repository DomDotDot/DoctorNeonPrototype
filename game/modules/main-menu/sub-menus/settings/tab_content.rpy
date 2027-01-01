################################################################################
## Раздел 4: Доступность, Фильтры контента, Моды и DLC — «Сумеречная гортензия»
################################################################################

screen settings_tab_content():
    $ cur_self_voicing = getattr(_preferences, "self_voicing", False)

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

            # Верхняя информационная плашка
            frame:
                style "twilight_card"
                padding (22, 14)

                hbox:
                    spacing 16
                    yalign 0.5
                    xfill True

                    add "gui/icons/ic_accessibility.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Доступность, фильтры контента и дополнения") style "twilight_card_title" size 22
                        text _("Защита от вспышек и тряски, контраст, синтезатор речи, возрастные фильтры, моды и DLC.") style "twilight_card_desc"

            # Две колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Комфорт для глаз, TTS и Фильтры контента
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
                                text _("Комфорт для глаз и спецвозможности") style "twilight_section_title"
                                text _("Фоточувствительность и TTS") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            $ is_reduce_flashes = bool(getattr(persistent, "reduce_flashes", False))
                            use ui_toggle_row(
                                _("Смягчить вспышки и мерцание"),
                                is_reduce_flashes,
                                [ToggleField(persistent, "reduce_flashes"), Function(renpy.save_persistent)],
                                desc_text=_("Заменяет резкие белые вспышки и стробоскоп на мягкий тёмный переход."),
                                tooltip_text=_("Рекомендуется при фоточувствительности или усталости глаз."),
                                active_tone="ice"
                            )

                            $ is_reduce_shake = bool(getattr(persistent, "reduce_screen_shake", False))
                            use ui_toggle_row(
                                _("Отключить тряску и качку камеры"),
                                is_reduce_shake,
                                [ToggleField(persistent, "reduce_screen_shake"), Function(renpy.save_persistent)],
                                desc_text=_("Убирает тряску экрана, покачивание, двоение и эффекты турбулентности."),
                                tooltip_text=_("Помогает при дискомфорте от движения и укачивании."),
                                active_tone="ice"
                            )

                            $ is_high_contrast = bool(getattr(_preferences, "high_contrast", False))
                            use ui_toggle_row(
                                _("Высокий контраст текста"),
                                is_high_contrast,
                                Preference("high contrast text", "toggle"),
                                desc_text=_("Повышает контрастность шрифта и подложки текста по всей игре."),
                                active_tone="ice"
                            )

                            use ui_section_divider()

                            vbox:
                                spacing 8
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Озвучивание интерфейса (TTS)") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    text _("Речь или буфер") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                hbox:
                                    spacing 10
                                    xfill True

                                    button:
                                        xsize 190
                                        ysize 46
                                        style "twilight_chip_btn"
                                        selected (not cur_self_voicing)
                                        action Preference("self voicing", "disable")
                                        text _("Выкл") style "twilight_chip_text" size 17

                                    button:
                                        xsize 190
                                        ysize 46
                                        style "twilight_chip_btn"
                                        selected (cur_self_voicing is True)
                                        action Preference("self voicing", "enable")
                                        tooltip _("Включить системный синтезатор речи Ren'Py (клавиша V)")
                                        text _("TTS (Речь)") style "twilight_chip_text" size 17

                                    button:
                                        xsize 190
                                        ysize 46
                                        style "twilight_chip_btn"
                                        selected (cur_self_voicing == "clipboard")
                                        action Preference("clipboard voicing", "enable")
                                        tooltip _("Копировать текущие реплики в буфер обмена (удобно для скринридеров и словарей)")
                                        text _("Буфер обмена") style "twilight_chip_text" size 17

                            button:
                                xfill True
                                ysize 44
                                style "twilight_mini_btn"
                                action Preference("accessibility menu")
                                tooltip _("Выбор системного голоса ОС, скорость TTS, приглушение фона и кернинг")
                                text _("Расширенные параметры Ren'Py (Shift+A)") style "twilight_mini_btn_text" size 18

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            text _("Фильтры контента") style "twilight_section_title"

                            use ui_toggle_row(
                                _("Взрослый контент (18+)"),
                                bool(persistent.sensitive_mode),
                                Function(toggle_sensitive_mode_with_check),
                                desc_text=_("Отображать откровенные и жестокие иллюстрации без цензуры."),
                                on_label=_("ВКЛЮЧЁН"),
                                off_label=_("ЦЕНЗУРА"),
                                active_tone="danger"
                            )

                            use ui_toggle_row(
                                _("ИИ-чувствительность"),
                                bool(persistent.ai_sensitive_mode),
                                Function(toggle_ai_sensitive_with_check),
                                desc_text=_("Скрывать иллюстрации, созданные с участием нейросетей."),
                                on_label=_("СКРЫТО"),
                                off_label=_("ВЫКЛ"),
                                active_tone="ice"
                            )

                # --------------------------------------------------------------
                # ПРАВАЯ КОЛОНКА: Моды и DLC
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
                                text _("Моды и коммьюнити") style "twilight_section_title"
                                text (_("Активны") if persistent.community_content_enabled else _("Выключены")):
                                    font UI_FONT_BOLD
                                    size 18
                                    color (UI_STATUS_OK if persistent.community_content_enabled else UI_TEXT_MUTED)
                                    xalign 1.0
                                    yalign 0.5

                            text _("Поддержка пользовательских модификаций, кастомных скриптов и фанатских переводов.") style "twilight_card_desc"

                            use ui_toggle_row(
                                _("Поддержка коммьюнити контента"),
                                bool(persistent.community_content_enabled),
                                [ToggleField(persistent, "community_content_enabled"), Function(renpy.save_persistent)],
                                tooltip_text=_("При включении на экране главного меню появится значок менеджера модов.")
                            )

                            button:
                                xfill True
                                ysize 52
                                style "twilight_button"
                                action ShowMenu("mod_manager_screen")
                                hbox:
                                    align (0.5, 0.5)
                                    spacing 10
                                    add "gui/icons/ic_puzzle.png" at ui_icon_interactive(22)
                                    text _("Открыть Менеджер Модов") style "twilight_button_text" size 20

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("DLC и дополнения") style "twilight_section_title"
                                text _("Официальный контент") font UI_FONT_MEDIUM size 18 color UI_STATUS_WARN xalign 1.0 yalign 0.5

                            text _("Загрузка сюжетных дополнений, артбуков, саундтрека и дополнительных материалов.") style "twilight_card_desc"

                            if not renpy.variant("web"):
                                button:
                                    xfill True
                                    ysize 52
                                    style "twilight_button"
                                    action Function(renpy.call_in_new_context, "dlc_manager_main", is_in_game=not main_menu)
                                    hbox:
                                        align (0.5, 0.5)
                                        spacing 10
                                        add "gui/icons/ic_dlc.png" at ui_icon_interactive(22)
                                        text _("Открыть Менеджер DLC") style "twilight_button_text" size 20
                            else:
                                frame:
                                    style "twilight_inset_frame"
                                    xfill True
                                    text _("DLC доступны только в версии для ПК") font UI_FONT_BODY size 18 color UI_TEXT_MUTED xalign 0.5
