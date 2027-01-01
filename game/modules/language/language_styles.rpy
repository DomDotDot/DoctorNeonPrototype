# ==============================================================================
# Semitone Resonance — Экран выбора языка (первый запуск и быстрый вызов)
# ==============================================================================

screen language_selection_screen():
    tag menu
    zorder 150
    modal True

    use ui_menu_backdrop(dim_alpha=0.68)
    key "game_menu" action Return()

    fixed:
        align (0.5, 0.5)
        xsize 1280
        ysize 820
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1280
            ysize 754

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 28)

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        text _("Выбор языка / Language Selection") style "twilight_title_text" xalign 0.5
                        use ui_section_divider()

                    fixed:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 624
                        use settings_tab_language(viewport_height=488, card_width=558)

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 772
            xsize 1280
            ysize 48

            if getattr(persistent, "community_content_enabled", False):
                button:
                    style "twilight_mini_btn"
                    padding (16, 10)
                    yalign 0.5
                    action ShowMenu("mod_manager_screen")
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_puzzle.png" at ui_icon_interactive(20)
                        text _("Менеджер модов") style "twilight_mini_btn_text"
            else:
                text _("ESC — Продолжить") style "twilight_footer_hint_text" yalign 0.5

            textbutton _("Подтвердить"):
                action Return()
                style "twilight_button"
                xsize 240
                ysize 48
                xalign 1.0
                yalign 0.5
