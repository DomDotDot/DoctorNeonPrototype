# --- MEMORY RECOLLECTION HUB SCREEN («Сумеречная гортензия») ---
screen memory_recollection():
    tag menu
    modal True
    zorder 25

    use ui_menu_backdrop(dim_alpha=0.60)
    key "game_menu" action (ShowMenu("main_menu") if main_menu else Return())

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

                    text _("Воспоминания") style "twilight_title_text" xalign 0.5
                    use ui_section_divider(width=460)
                    null height 8

                    textbutton _("Галерея CG"):
                        action ShowMenu("gallery")
                        style "twilight_button"

                    textbutton _("Флешбеки"):
                        action ShowMenu("flashback_gallery")
                        style "twilight_button"

                    if renpy.has_screen("achievements_screen"):
                        textbutton _("Достижения"):
                            action ShowMenu("achievements_screen")
                            style "twilight_button"

                    textbutton _("Титры"):
                        action ShowMenu("credits_recollection_menu")
                        style "twilight_button"

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 570
            xsize 680
            ysize 50

            textbutton _("Назад"):
                action (ShowMenu("main_menu") if main_menu else Return())
                style "twilight_button_secondary"
                xalign 0.5
                yalign 0.5
