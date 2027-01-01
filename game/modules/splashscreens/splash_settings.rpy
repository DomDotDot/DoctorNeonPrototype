screen splash_settings():
    tag menu
    use ui_menu_backdrop(dim_alpha=0.68)

    fixed:
        align (0.5, 0.5)
        xsize 820
        ysize 440

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (48, 38)

            vbox:
                style "modern_vbox"
                spacing 20
                xfill True
                yalign 0.5

                text _("Начальная настройка") style "twilight_title_text" xalign 0.5
                use ui_section_divider(width=520)

                text _("В следующем меню вы можете задать параметры игры. Эти настройки можно изменить в любой момент."):
                    font UI_FONT_BODY
                    size 21
                    color UI_TEXT_SECONDARY
                    text_align 0.5
                    xalign 0.5
                    layout "subtitle"

                null height 10
                textbutton _("Подтвердить") action Return() style "twilight_button" xsize 280 ysize 54

        use ui_panel_hydrangeas(tl_size=135, br_size=105)
