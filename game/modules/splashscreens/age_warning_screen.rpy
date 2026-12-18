# ==============================================================================
# Экран предупреждения о контенте 18+ — «Сумеречная гортензия»
# ==============================================================================

screen age_warning():
    tag menu
    modal True
    zorder 100

    use ui_menu_backdrop(dim_alpha=0.72)

    fixed:
        align (0.5, 0.5)
        xsize 1340
        ysize 930
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (42, 28)

            vbox:
                spacing 14
                xfill True
                yfill True

                # 1. Верхний баннер
                frame:
                    style "twilight_card_danger"
                    padding (22, 14)

                    hbox:
                        spacing 16
                        yalign 0.5
                        xfill True

                        add "gui/icons/ic_warning.png" at ui_icon_tf(30, UI_STATUS_DANGER)
                        vbox:
                            yalign 0.5
                            spacing 2
                            text _("Внимание: Возрастной рейтинг 18+") font UI_FONT_DISPLAY_BOLD size 30 color UI_STATUS_DANGER
                            text _("Материалы и темы предназначены исключительно для совершеннолетней аудитории.") style "twilight_card_desc"

                        frame:
                            xalign 1.0
                            yalign 0.5
                            background (Solid(UI_STATUS_DANGER_BG) if persistent.sensitive_mode else Solid("#0e1d3acc"))
                            padding (14, 7)
                            text (_("Режим 18+: Включён") if persistent.sensitive_mode else _("Режим 18+: Цензура")):
                                font UI_FONT_BOLD
                                size 17
                                color (UI_STATUS_DANGER if persistent.sensitive_mode else UI_TEXT_SECONDARY)

                # 2. Сетка тематических триггеров (2×3)
                frame:
                    style "twilight_card"
                    padding (20, 14)
                    xfill True

                    vbox:
                        spacing 10
                        xfill True

                        text _("Тематические триггеры и элементы повествования") style "twilight_section_title"

                        grid 2 3:
                            spacing 12
                            xfill True

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Жестокое насилие и кровь") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Физическая расправа, оружие, травмы и ранения.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Боди-хоррор и паразиты") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Изувеченные тела, паразиты, трипофобия, мутации.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Психологическое насилие") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Газлайтинг, манипуляции, потеря контроля, темы суицида.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Сексуализированный подтекст") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Намёки на принуждение, одурманивающие вещества.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Табуированная лексика и вещества") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Ненормативная лексика, алкоголь, психоактивные вещества.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 3
                                    text _("Ограничение 18+") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY
                                    text _("Если вы чувствительны к этим темам, воздержитесь от прохождения.") font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY layout "subtitle"

                # 3. Параметры контента
                frame:
                    style "twilight_card"
                    padding (20, 14)
                    xfill True

                    vbox:
                        spacing 10
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("Параметры контента") style "twilight_section_title"
                            text _("Можно изменить в любой момент в Настройках") style "twilight_hint_text" xalign 1.0 yalign 0.5

                        use ui_toggle_row(
                            _("Взрослый контент (Режим 18+)"),
                            bool(persistent.sensitive_mode),
                            Function(toggle_sensitive_mode_with_check),
                            desc_text=(_("Откровенные и жестокие иллюстрации (CG) отображаются без цензуры.") if persistent.sensitive_mode else _("Откровенные иллюстрации заменены цензурными версиями (влияет только на CG).")),
                            on_label=_("ВКЛЮЧЁН"),
                            off_label=_("ЦЕНЗУРА"),
                            active_tone="danger"
                        )

                        use ui_toggle_row(
                            _("ИИ-чувствительность (AI Sensitive Mode)"),
                            bool(persistent.ai_sensitive_mode),
                            Function(toggle_ai_sensitive_with_check),
                            desc_text=(_("Изображения с участием нейросетей скрыты и заменены заглушками.") if persistent.ai_sensitive_mode else _("Иллюстрации отображаются в штатном режиме.")),
                            on_label=_("СКРЫТО"),
                            off_label=_("ВЫКЛ"),
                            active_tone="ice"
                        )

                text _("Настройка «Режим 18+» влияет только на иллюстрации (CG). Текстовое повествование остаётся неизменным."):
                    font UI_FONT_BODY
                    size 17
                    color UI_TEXT_MUTED
                    text_align 0.5
                    xalign 0.5

                null yfill True
                use ui_section_divider()

                # 4. Навигация
                hbox:
                    spacing 24
                    xalign 0.5

                    textbutton _("В главное меню"):
                        action Return("cancel")
                        style "twilight_button_secondary"
                        xsize 260
                        ysize 52

                    textbutton _("Далее"):
                        action Return("next")
                        style "twilight_button_danger"
                        xsize 260
                        ysize 52

        use ui_panel_hydrangeas(tl_size=145, br_size=110)

    key "game_menu" action Return("cancel")
