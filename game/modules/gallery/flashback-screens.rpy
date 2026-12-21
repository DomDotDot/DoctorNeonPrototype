# --- ГАЛЕРЕЯ ФЛЕШБЕКОВ («Сумеречная гортензия») ---

init python:
    def flashback_delayed_thumb(st, at, item, delay):
        if st < delay:
            return renpy.displayable("gallery_locked"), delay - st
        return item.get_thumbnail_displayable(), None

screen flashback_thumbnail_button(item, delay_time=0.05):
    button:
        xysize (368, 214)
        background UI_FRAME_CARD_IDLE
        hover_background UI_FRAME_CARD_HOVER
        padding (8, 8)
        hover_sound UI_SFX_CARD_HOVER
        activate_sound (UI_SFX_CONFIRM if item.is_unlocked() else UI_SFX_LOCKED)

        fixed:
            xysize (352, 198)
            align (0.5, 0.5)

            if item.is_unlocked():
                add DynamicDisplayable(flashback_delayed_thumb, item=item, delay=delay_time)

                frame:
                    background Solid("#071022d9")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    text "[item.name!t]" font UI_FONT_SEMIBOLD size 18 color UI_TEXT_PRIMARY align (0.0, 0.5)
            else:
                add item.get_thumbnail_displayable()
                add Solid("#07102288")
                add "gui/icons/ic_lock.png" at ui_icon_tf(42, "#8aa8ce") alpha 0.65
                frame:
                    background Solid("#071022cc")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    text _("Воспоминание закрыто") font UI_FONT_MEDIUM size 17 color UI_TEXT_MUTED align (0.5, 0.5)

        if item.is_unlocked():
            action Replay(item.label, locked=False)
        else:
            action NullAction()


screen flashback_gallery():
    tag menu
    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action ShowMenu("memory_recollection")

    default page = 0
    default has_paginated = False
    $ fb_rows = 3
    $ fb_cols = 3
    $ fb_cells = fb_rows * fb_cols

    $ max_page = (len(flashback_items) - 1) // fb_cells if len(flashback_items) > 0 else 0
    $ start_index = page * fb_cells
    $ end_index = min(start_index + fb_cells, len(flashback_items))
    $ current_items = flashback_items[start_index:end_index]

    fixed:
        align (0.5, 0.5)
        xsize 1400
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка (внутри шапка и сетка 3×3)
        fixed:
            xpos 0
            ypos 0
            xsize 1400
            ysize 854

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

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
                                text _("Флешбеки") style "twilight_title_text" text_align 0.0
                            text _("Повторный просмотр ключевых сцен") style "twilight_hint_text" xalign 1.0 yalign 0.5

                        use ui_section_divider()

                    fixed:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 728

                        if len(flashback_items) == 0:
                            text _("Пока нет открытых воспоминаний.") font UI_FONT_BODY size 22 color UI_TEXT_MUTED align (0.5, 0.5)
                        else:
                            grid fb_cols fb_rows:
                                spacing 18
                                align (0.5, 0.5)

                                for i, item in enumerate(current_items):
                                    $ delay_val = i * 0.05 if has_paginated else 0.0
                                    use flashback_thumbnail_button(item, delay_val) id ("fb_thumb_p" + str(page) + "_" + item.name.replace(" ", "_"))

                                for i in range(fb_cells - len(current_items)):
                                    null width 368 height 214

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1400
            ysize 48

            text _("ESC — Вернуться в Воспоминания") style "twilight_footer_hint_text" yalign 0.5

            hbox:
                xalign 0.5
                spacing 16
                yalign 0.5

                button:
                    style "twilight_mini_btn"
                    xsize 52
                    ysize 44
                    padding (0, 0)
                    sensitive (page > 0)
                    action [SetScreenVariable("page", max(0, page - 1)), SetScreenVariable("has_paginated", True)]
                    add "gui/icons/ic_left.png" at ui_icon_interactive(22)

                text _("Страница [page+1] / [max_page+1]") font UI_FONT_SEMIBOLD size 19 color UI_TEXT_PRIMARY outlines [ (2, "#050b18e6", 0, 1) ] yalign 0.5

                button:
                    style "twilight_mini_btn"
                    xsize 52
                    ysize 44
                    padding (0, 0)
                    sensitive (page < max_page)
                    action [SetScreenVariable("page", min(max_page, page + 1)), SetScreenVariable("has_paginated", True)]
                    add "gui/icons/ic_right.png" at ui_icon_interactive(22)

            textbutton _("Назад"):
                action ShowMenu("memory_recollection")
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5
