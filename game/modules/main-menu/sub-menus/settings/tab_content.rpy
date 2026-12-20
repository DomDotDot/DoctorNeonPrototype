################################################################################
## Раздел 3: Доступность, Контент, Моды и DLC — «Сумеречная гортензия»
################################################################################

screen settings_tab_content():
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
                        text _("Управление шейдерами, размером шрифта, возрастными фильтрами, модами и DLC.") style "twilight_card_desc"

            # Две колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Оптимизация и Фильтры
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            text _("Оптимизация и интерфейс") style "twilight_section_title"

                            $ is_gpu_on = not bool(getattr(persistent, "disable_gpu_animations", False))
                            use ui_toggle_row(
                                _("GPU-анимации и шейдеры"),
                                is_gpu_on,
                                ToggleField(persistent, "disable_gpu_animations"),
                                desc_text=_("Параллакс, частицы сакуры, вращение цветков и VHS-шейдер."),
                                tooltip_text=_("Отключите на слабых системах для снижения нагрузки на GPU.")
                            )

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

                            $ is_large_font = bool(getattr(persistent, "font_size_large", False))
                            use ui_toggle_row(
                                _("Крупный шрифт диалогов"),
                                is_large_font,
                                ToggleField(persistent, "font_size_large"),
                                desc_text=_("Увеличивает кегль текста реплик для комфортного чтения.")
                            )

                            $ is_hide_ach = bool(getattr(persistent, "hide_achievement_notifications", False))
                            use ui_toggle_row(
                                _("Скрывать всплывающие ачивки"),
                                is_hide_ach,
                                ToggleField(persistent, "hide_achievement_notifications"),
                                desc_text=_("Отключает тост-уведомления о достижениях во время чтения."),
                                on_label=_("СКРЫТЫ"),
                                off_label=_("ВИДНЫ"),
                                active_tone="warn"
                            )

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
                                ToggleField(persistent, "community_content_enabled"),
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
