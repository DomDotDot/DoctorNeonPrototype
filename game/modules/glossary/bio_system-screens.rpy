# ==============================================================================
# Глоссарий / Досье персонажей — Единый стиль «Сумеречная гортензия»
# ==============================================================================

image oga_prof_img = "images/sprites/oganesson/oganesson shadowed.avif"
image sera_prof_img = "images/sprites/seraphina/seraphina neutral.avif"
image unknown_prof_img = "images/sprites/illusion/illusion shadowed.avif"

screen bio_menu():
    tag menu
    modal True

    use ui_menu_backdrop(dim_alpha=0.70)
    key "game_menu" action (ShowMenu("main_menu") if main_menu else Return())

    fixed:
        align (0.5, 0.5)
        xsize 1680
        ysize 950
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1680
            ysize 884

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (40, 26)

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        hbox:
                            xfill True
                            yalign 0.5
                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                text _("Глоссарий персонажей") style "twilight_title_text" text_align 0.0
                            text _("Досье и открытая информация") style "twilight_hint_text" xalign 1.0 yalign 0.5

                        use ui_section_divider()

                    hbox:
                        xpos 0
                        ypos 74
                        spacing 28
                        xfill True
                        ysize 758

                        # --- ЛЕВАЯ КОЛОНКА: СПИСОК ПЕРСОНАЖЕЙ ---
                        frame:
                            style "twilight_card"
                            xsize 320
                            yfill True
                            padding (16, 16)

                            viewport:
                                mousewheel True
                                draggable True
                                scrollbars "vertical"
                                xfill True
                                yfill True
                                side_spacing 10

                                vbox:
                                    spacing 8
                                    xfill True
                                    for char in all_bios:
                                        if char.seen:
                                            $ _is_sel = (active_bio_char == char)
                                            button:
                                                xfill True
                                                ysize 50
                                                padding (16, 8)
                                                background (UI_FRAME_BTN_SEL if _is_sel else UI_FRAME_CARD_IDLE)
                                                hover_background UI_FRAME_CARD_HOVER
                                                hover_sound UI_SFX_CARD_HOVER
                                                activate_sound UI_SFX_CARD_CLICK
                                                action [SetVariable("active_bio_char", char), Function(track_bio_char, char.id)]
                                                text char.name:
                                                    font (UI_FONT_DISPLAY_BOLD if _is_sel else UI_FONT_DISPLAY)
                                                    size 24
                                                    color ("#ffffff" if _is_sel else UI_TEXT_SECONDARY)
                                                    yalign 0.5
                                        else:
                                            frame:
                                                background Solid("#0b162e88")
                                                xfill True
                                                ysize 50
                                                padding (16, 8)
                                                text "???" font UI_FONT_DISPLAY size 24 color UI_TEXT_MUTED yalign 0.5

                        # --- ПРАВАЯ ЧАСТЬ: ПОРТРЕТ И ДОСЬЕ ---
                        if active_bio_char:
                            hbox:
                                spacing 26
                                xfill True
                                yfill True

                                frame:
                                    style "twilight_card"
                                    xsize 410
                                    yfill True
                                    padding (12, 12)
                                    if active_bio_char.name_known:
                                        add active_bio_char.image_tag:
                                            fit "contain"
                                            xalign 0.5
                                            yalign 1.0
                                    else:
                                        add "unknown_prof_img":
                                            fit "contain"
                                            xalign 0.5
                                            yalign 1.0

                                frame:
                                    style "twilight_card"
                                    xfill True
                                    yfill True
                                    padding (28, 22)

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

                                            hbox:
                                                spacing 14
                                                yalign 0.5
                                                text active_bio_char.get_display_name() font UI_FONT_DISPLAY_BOLD size 44 color UI_ACCENT_ICE
                                                text active_bio_char.get_display_gender() font UI_FONT_BODY size 28 color UI_TEXT_MUTED yalign 0.6

                                            use ui_section_divider()

                                            use bio_row(_("Имя"), active_bio_char.get_display_name())
                                            if active_bio_char.aliases:
                                                use bio_row(_("Псевдонимы"), ", ".join(active_bio_char.aliases))

                                            hbox:
                                                spacing 48
                                                use bio_field(_("Рост"), active_bio_char.height)
                                                use bio_field(_("Возраст"), active_bio_char.age)

                                            use bio_row(_("Волосы"), active_bio_char.hair)
                                            use bio_row(_("Глаза"), active_bio_char.eyes)
                                            use bio_row(_("Одежда"), active_bio_char.clothes)
                                            null height 4
                                            use bio_row(_("Характер"), active_bio_char.personality)
                                            use bio_row(_("Роль"), active_bio_char.role)
                                            use bio_row(_("Элемент"), active_bio_char.element)
                                            use bio_row(_("Интересы"), ", ".join(active_bio_char.get_engages_list()))

                                            null height 8
                                            use ui_section_divider()
                                            null height 4

                                            text _("Описание") font UI_FONT_DISPLAY_BOLD size 28 color UI_TEXT_PRIMARY

                                            vbox:
                                                spacing 14
                                                if active_bio_char.desc_level > 0:
                                                    for i in range(active_bio_char.desc_level):
                                                        if i < len(active_bio_char.desc_stages):
                                                            text active_bio_char.desc_stages[i] font UI_FONT_BODY color UI_TEXT_PRIMARY layout "subtitle" size 20 line_spacing 5
                                                else:
                                                    text _("Информация пока недоступна.") font UI_FONT_BODY color UI_TEXT_MUTED italic True size 20

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 902
            xsize 1680
            ysize 48

            text _("ESC — Вернуться назад") style "twilight_footer_hint_text" yalign 0.5

            textbutton _("Закрыть"):
                action (ShowMenu("main_menu") if main_menu else Return())
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5

screen bio_row(label_t, value_t):
    hbox:
        spacing 18
        text label_t:
            min_width 180
            font UI_FONT_BOLD
            color UI_ACCENT_ICE
            size 20
        text value_t:
            font UI_FONT_BODY
            color UI_TEXT_PRIMARY
            size 20
            layout "subtitle"

screen bio_field(label_t, value_t):
    hbox:
        spacing 10
        text label_t + ":":
            font UI_FONT_BOLD
            color UI_ACCENT_ICE
            size 20
        text value_t:
            font UI_FONT_BODY
            color UI_TEXT_PRIMARY
            size 20
