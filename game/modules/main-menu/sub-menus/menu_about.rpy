################################################################################
## Саб-меню «Об игре» и экраны информации — «Сумеречная гортензия»
################################################################################

screen about_menu():
    tag menu
    zorder 25
    modal True

    use ui_menu_backdrop(dim_alpha=0.60)
    key "game_menu" action ShowMenu("main_menu")

    fixed:
        align (0.5, 0.5)
        xsize 680
        ysize 620
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 680
            ysize 552

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (48, 36)

                vbox:
                    style "modern_vbox"
                    spacing 16
                    xfill True

                    text _("Об игре") style "twilight_title_text" xalign 0.5
                    use ui_section_divider(width=460)
                    null height 8

                    use icon_button("gui/icons/ic_gamepad.png", _("Управление"), action=ShowMenu("help"), btn_style="twilight_button")
                    use icon_button("gui/icons/ic_info.png", _("Лицензия"), action=ShowMenu("license_screen"), btn_style="twilight_button")
                    use icon_button("gui/icons/ic_play.png", _("Титры"), action=ShowMenu("credits_screen"), btn_style="twilight_button")
                    use icon_button("gui/icons/ic_reset.png", _("Обновление"), action=ShowMenu("update_screen"), btn_style="twilight_button")

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 570
            xsize 680
            ysize 50

            textbutton _("Назад") action ShowMenu("main_menu") style "twilight_button_secondary" xalign 0.5 yalign 0.5


################################################################################
## Экраны информации
################################################################################

screen license_screen():
    tag menu
    zorder 25
    modal True
    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action ShowMenu("about_menu")

    fixed:
        align (0.5, 0.5)
        xsize 1120
        ysize 880
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1120
            ysize 814

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (46, 28)

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        text _("Лицензия и источники музыки") style "twilight_title_text" xalign 0.5
                        use ui_section_divider()

                    viewport:
                        xpos 0
                        ypos 74
                        mousewheel True
                        draggable True
                        scrollbars "vertical"
                        xfill True
                        ysize 684
                        side_spacing 14

                        vbox:
                            spacing 16
                            xfill True

                            text _("Музыка") style "twilight_section_title" size 26
                            text "ksho - Purge Protocol\n{a=https://www.youtube.com/watch?v=BecKecHBOdc}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Factorio - Swell Pad\n{a=https://www.youtube.com/watch?v=2C8-u0IkQVk}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Rewrite - Potted One\n{a=https://www.youtube.com/watch?v=2C8-u0IkQVk}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Rewrite - Sorrowless\n{a=https://www.youtube.com/watch?v=rIwl2cDwStw}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Rewrite - Rememberance" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Rewrite - Reply" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "PRESSURE - One Way Trip\n{a=https://www.youtube.com/watch?v=8yFUzUmWe4M}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "PRESSURE - First Theme" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Steins;Gate - Self Affirmation" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Steins;Gate - Quiet Air" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Steins;Gate - Chaos Mind" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Steins;Gate - SERN" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Occultic;Nine - OVERCAST-EYES" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Occultic;Nine - GRAY HEARTS" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Occultic;Nine - LISTEN" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "CHAOS;HEAD - Colors" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Shadows of Doubt - Revpad" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Shadows of Doubt - LD Celts" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Shadows of Doubt - FM Modul" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Intravenous - Initiation (Inactive)" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Avery Alexander - HRT\n{a=https://www.youtube.com/watch?v=7OpLRMyiueY}Источник{/a}" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "AND ONE - Angel Eyes" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Ezio Bosso - Rain, In Your Black Eyes" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Ever 17: The Out of Infinity - Karma" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Date a Live - Marionettica" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "Brandon Fiechter - Eyes of the Forest" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "God Smiles - Tilman Sillescu" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY

                            null height 10
                            text _("Музыка в меню") style "twilight_section_title" size 26
                            text "1 — NightMare" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "2 — FearForUnreal" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                            text "3 — Sorrowless" font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 832
            xsize 1120
            ysize 48
            text _("ESC — Вернуться назад") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") action ShowMenu("about_menu") style "twilight_button_secondary" xalign 1.0 yalign 0.5 xsize 190 ysize 44


init python:
    def open_dev_credits_url(url="https://dotprod.itch.io/"):
        grant_achievement("behind_the_scenes")
        renpy.open_url(url)
        return None


screen credits_screen():
    tag menu
    zorder 25
    modal True
    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action ShowMenu("about_menu")

    fixed:
        align (0.5, 0.5)
        xsize 1060
        ysize 740
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1060
            ysize 674

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (48, 30)

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        text _("Титры") style "twilight_title_text" xalign 0.5
                        use ui_section_divider()

                    viewport:
                        xpos 0
                        ypos 74
                        mousewheel True
                        draggable True
                        scrollbars "vertical"
                        xfill True
                        ysize 540
                        side_spacing 14

                        vbox:
                            spacing 18
                            xfill True

                            text _("Спасибо за игру в этот прототип. Это моя первая визуальная новелла, и я многому научился в процессе её создания. Я надеюсь, что вам понравится история и персонажи, и я с нетерпением жду возможности поделиться с вами остальной частью истории в будущем."):
                                font UI_FONT_BODY
                                size 21
                                color UI_TEXT_PRIMARY
                                line_spacing 6

                            frame:
                                style "twilight_card"
                                vbox:
                                    spacing 12
                                    xfill True

                                    hbox:
                                        spacing 10
                                        yalign 0.5
                                        text _("Автор и разработчик:") font UI_FONT_SEMIBOLD size 20 color UI_TEXT_SECONDARY yalign 0.5
                                        textbutton "{u}Dot (itch.io){/u}":
                                            action Function(open_dev_credits_url, "https://dotprod.itch.io/")
                                            text_font UI_FONT_BOLD
                                            text_size 20
                                            text_color UI_ACCENT_ICE
                                            text_hover_color "#ffffff"
                                            background None
                                            padding (4, 2)
                                            yalign 0.5

                                    hbox:
                                        spacing 10
                                        yalign 0.5
                                        text _("Тестировщик и вдохновитель:") font UI_FONT_SEMIBOLD size 20 color UI_TEXT_SECONDARY
                                        text "Overhappy_Avali" font UI_FONT_BOLD size 20 color UI_TEXT_PRIMARY

                            # Повторный просмотр титров (перенесено из прежнего меню Воспоминаний)
                            $ _vol1_credits_open = getattr(persistent, "unlock_gallery", False) or getattr(persistent, "credits_vol1_unlocked", False) or getattr(persistent, "cutcene_vol_1_end_unlocked", False) or getattr(persistent, "chapter_5_unlocked", False)
                            $ _vol2_credits_open = getattr(persistent, "unlock_gallery", False) or getattr(persistent, "credits_vol2_unlocked", False) or getattr(persistent, "main_menu_level", 0) >= 7

                            frame:
                                style "twilight_card"
                                xfill True
                                vbox:
                                    spacing 14
                                    xfill True

                                    text _("Повторный просмотр титров") style "twilight_section_title" size 23
                                    text _("Открывается после завершения соответствующего тома истории.") style "twilight_hint_text"

                                    vbox:
                                        spacing 10
                                        xfill True

                                        textbutton (_("Том 1 — Синяя Ворона") if _vol1_credits_open else _("Том 1 — Закрыто")):
                                            sensitive _vol1_credits_open
                                            action Replay("credits_replay_vol1", locked=False)
                                            style "twilight_button"
                                            xsize 560
                                            xalign 0.5

                                        textbutton (_("Том 2 — Резонирующий Диссонанс") if _vol2_credits_open else _("Том 2 — Закрыто")):
                                            sensitive _vol2_credits_open
                                            action Replay("credits_replay_vol2", locked=False)
                                            style "twilight_button"
                                            xsize 560
                                            xalign 0.5

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 692
            xsize 1060
            ysize 48
            text _("ESC — Вернуться назад") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") action ShowMenu("about_menu") style "twilight_button_secondary" xalign 1.0 yalign 0.5 xsize 190 ysize 44


screen update_screen():
    tag menu
    zorder 25
    modal True
    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action ShowMenu("about_menu")

    fixed:
        align (0.5, 0.5)
        xsize 960
        ysize 620
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 960
            ysize 554

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (48, 30)

                vbox:
                    spacing 18
                    xfill True

                    text _("Обновление") style "twilight_title_text" xalign 0.5
                    use ui_section_divider()

                    frame:
                        style "twilight_card"
                        xfill True
                        vbox:
                            spacing 12
                            text _("Текущая версия: [config.version]") font UI_FONT_BOLD size 24 color UI_ACCENT_ICE
                            text _("Список изменений:") font UI_FONT_SEMIBOLD size 20 color UI_TEXT_PRIMARY
                            text _("• Единый дизайн интерфейса «Сумеречная гортензия»\n• Оптимизация и DLC-контент") font UI_FONT_BODY size 20 color UI_TEXT_SECONDARY line_spacing 6

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 572
            xsize 960
            ysize 48
            text _("ESC — Вернуться назад") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") action ShowMenu("about_menu") style "twilight_button_secondary" xalign 1.0 yalign 0.5 xsize 190 ysize 44
