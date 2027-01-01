# ==============================================================================
# Экран дисклеймера об использовании нейросетей — «Сумеречная гортензия»
# ==============================================================================

init python:
    def save_ai_disclaimer_notification():
        title = _("Использование нейросетей (AI)")
        msg = _(
            "Спасибо, что решили познакомиться с моей историей.\n\n"
            "Все фоны, спрайты персонажей и иллюстрации (CG) были созданы с помощью нейросетей (AI). "
            "Сюжет, диалоги, характеры героев и сценарий являются полностью авторской работой. "
            "Музыка проекта распространяется по лицензии Royalty-Free.\n\n"
            "Вы можете в любой момент настроить режим ИИ-чувствительности или режим 18+ в меню настроек игры."
        )
        if hasattr(store, "add_notification"):
            add_notification("ai_disclaimer", title, msg)

screen ai_disclaimer():
    tag menu
    modal True
    zorder 100

    use ui_menu_backdrop(dim_alpha=0.72)

    fixed:
        align (0.5, 0.5)
        xsize 1340
        ysize 940
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1340
            ysize 870

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                vbox:
                    spacing 14
                    xfill True

                    # 1. Верхний баннер (левый отступ от гортензии)
                    frame:
                        style "twilight_card"
                        padding (56, 14, 22, 14)

                        hbox:
                            spacing 16
                            yalign 0.5
                            xfill True

                            add "gui/icons/ic_info.png" at ui_icon_tf(30, UI_ACCENT_ICE)
                            vbox:
                                yalign 0.5
                                spacing 2
                                text _("Использование нейросетей и авторский контент") font UI_FONT_DISPLAY_BOLD size 30 color UI_TEXT_PRIMARY
                                text _("Информация об авторстве сценария, визуальных технологиях и лицензиях.") style "twilight_card_desc"

                            frame:
                                xalign 1.0
                                yalign 0.5
                                background (Solid(UI_STATUS_OK_BG) if persistent.ai_sensitive_mode else Solid(UI_STATUS_INFO_BG))
                                padding (14, 7)
                                text (_("ИИ-графика скрыта") if persistent.ai_sensitive_mode else _("ИИ-графика активна")):
                                    font UI_FONT_BOLD
                                    size 17
                                    color (UI_STATUS_OK if persistent.ai_sensitive_mode else UI_ACCENT_ICE)

                    # 2. Обращение автора
                    frame:
                        style "twilight_card"
                        padding (24, 16)
                        xfill True

                        viewport:
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            xfill True
                            ysize 310
                            side_spacing 12

                            vbox:
                                spacing 12
                                xfill True

                                text _("Привет, дорогой игрок!") font UI_FONT_DISPLAY_BOLD size 26 color UI_ACCENT_ICE xalign 0.5

                                text _("""Спасибо, что решили познакомиться с моей историей. Прежде чем вы окунётесь в этот мир, я хочу быть с вами полностью честным.

Я не художник, а в первую очередь рассказчик. У меня в голове родилась история с персонажами, которых я полюбил, и мне безумно хотелось поделиться ею с кем-то ещё. Визуальная новелла показалась мне идеальным форматом для этого.

Чтобы «оживить» мир и героев, я использовал современные технологии — все фоны, спрайты персонажей и иллюстрации (CG) были созданы с помощью нейросетей (AI). Это стало тем самым мостиком, который позволил визуализировать задуманное.

При этом всё остальное — сюжет, диалоги, характеры персонажей и сама идея — это полностью авторская работа, в которую вложена душа.

Музыка в игре распространяется по лицензии Royalty-Free, за что огромная благодарность её авторам. Эта новелла не является коммерческим проектом и создана исключительно из любви к историям."""):
                                    font UI_FONT_BODY
                                    size 19
                                    color UI_TEXT_PRIMARY
                                    line_spacing 4
                                    text_align 0.5
                                    xalign 0.5
                                    layout "subtitle"

                                text _("Спасибо за ваше понимание! Надеюсь, вам понравится путешествие, которое вас ждёт."):
                                    font UI_FONT_SEMIBOLD
                                    size 19
                                    color UI_ACCENT_ICE
                                    xalign 0.5
                                    text_align 0.5

                    # Плашка про Центр Уведомлений
                    frame:
                        style "twilight_inset_frame"
                        xfill True
                        hbox:
                            spacing 12
                            yalign 0.5
                            add "gui/icons/ic_bell.png" at ui_icon_tf(20, UI_ACCENT_ICE)
                            text _("Текст данного обращения автоматически сохранён в Центре уведомлений главного меню.") font UI_FONT_MEDIUM size 18 color UI_TEXT_SECONDARY yalign 0.5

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
                                _("ИИ-чувствительность (AI Sensitive Mode)"),
                                bool(persistent.ai_sensitive_mode),
                                Function(toggle_ai_sensitive_with_check),
                                desc_text=(_("Изображения с участием нейросетей скрыты и заменены заглушками.") if persistent.ai_sensitive_mode else _("Иллюстрации отображаются в штатном режиме.")),
                                active_tone="ice"
                            )

                            use ui_toggle_row(
                                _("Взрослый контент (Режим 18+)"),
                                bool(persistent.sensitive_mode),
                                Function(toggle_sensitive_mode_with_check),
                                desc_text=(_("Откровенные и жестокие иллюстрации (CG) отображаются без цензуры.") if persistent.sensitive_mode else _("Откровенные иллюстрации заменены цензурными версиями (влияет только на CG).")),
                                active_tone="danger"
                            )

            use ui_panel_hydrangeas(tl_size=130, br_size=105)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 888
            xsize 1340
            ysize 52

            hbox:
                spacing 24
                xalign 0.5
                yalign 0.5

                textbutton _("Назад"):
                    action Return("back")
                    style "twilight_button_secondary"
                    xsize 260
                    ysize 52

                textbutton _("Начать игру"):
                    action Return("start")
                    style "twilight_button_ok"
                    xsize 260
                    ysize 52

    key "game_menu" action Return("back")
