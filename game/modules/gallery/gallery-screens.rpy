# --- ГАЛЕРЕЯ CG («Сумеречная гортензия») ---
transform gal_thumb_hover:
    zoom 1.03
    ease 0.18 zoom 1.03

image gallery_locked_thumb:
    Composite(
        (352, 198),
        (0, 0), Solid("#0b162e"),
        (152, 75), Transform("gui/icons/ic_lock.png", xysize=(48, 48), matrixcolor=TintMatrix("#8aa8ce"), alpha=0.55)
    )

init python:
    def gallery_delayed_thumb(st, at, item, delay):
        if st < delay:
            return renpy.displayable("gallery_skeleton_thumb"), delay - st
        return item.get_thumbnail_displayable(), None

screen gallery_thumbnail_button(item, delay_time=0.25):
    button:
        xysize (gal_thumb_x + 16, gal_thumb_y + 16)
        background UI_FRAME_CARD_IDLE
        hover_background UI_FRAME_CARD_HOVER
        padding (8, 8)
        hover_sound UI_SFX_CARD_HOVER
        activate_sound (UI_SFX_CARD_CLICK if item.is_unlocked() else UI_SFX_LOCKED)

        fixed:
            xysize (gal_thumb_x, gal_thumb_y)
            align (0.5, 0.5)

            if item.is_unlocked():
                add DynamicDisplayable(gallery_delayed_thumb, item=item, delay=delay_time)

                frame:
                    background Solid("#071022d9")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    hbox:
                        xfill True
                        yalign 0.5
                        text "[item.name!t]" font UI_FONT_SEMIBOLD size 18 color UI_TEXT_PRIMARY align (0.0, 0.5)
                        text item.get_count_text() font UI_FONT_MEDIUM size 17 color UI_ACCENT_ICE align (1.0, 0.5)
            else:
                add item.get_thumbnail_displayable()
                frame:
                    background Solid("#071022aa")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    text _("Закрыто") font UI_FONT_MEDIUM size 17 color UI_TEXT_MUTED align (0.5, 0.5)

            if not renpy.loadable(item.thumb) and not renpy.has_image(item.thumb):
                text _("Нет файла:\n[item.thumb]"):
                    font UI_FONT_BODY
                    size 16
                    color UI_STATUS_DANGER
                    align (0.5, 0.5)
                    text_align 0.5

        if item.is_unlocked():
            action Show("gallery_view", item=item)
        else:
            action NullAction()


# --- ЭКРАН МЕНЮ ГАЛЕРЕИ ---
screen gallery():
    tag menu
    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action ShowMenu("memory_recollection")

    default page = 0
    default has_paginated = False

    $ max_page = (len(gallery_items) - 1) // gal_cells if len(gallery_items) > 0 else 0
    $ start_index = page * gal_cells
    $ end_index = min(start_index + gal_cells, len(gallery_items))
    $ current_items = gallery_items[start_index:end_index]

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
                                text _("Галерея CG") style "twilight_title_text" text_align 0.0
                            text _("Страница [page+1] из [max_page+1]") style "twilight_hint_text" xalign 1.0 yalign 0.5

                        use ui_section_divider()

                    fixed:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 728

                        if len(gallery_items) == 0:
                            text _("Пока нет открытых иллюстраций.") font UI_FONT_BODY size 22 color UI_TEXT_MUTED align (0.5, 0.5)
                        else:
                            grid gal_cols gal_rows:
                                spacing 18
                                align (0.5, 0.5)

                                for i, item in enumerate(current_items):
                                    $ delay_val = i * 0.05 if has_paginated else 0.0
                                    use gallery_thumbnail_button(item, delay_val) id ("gal_thumb_p" + str(page) + "_" + item.name.replace(" ", "_"))

                                for i in range(gal_cells - len(current_items)):
                                    null width (gal_thumb_x + 16) height (gal_thumb_y + 16)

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


# --- ЭКРАН ПРОСМОТРА (СЛАЙДШОУ) ---
screen gallery_view(item):
    modal True
    tag menu

    on "show" action [Function(track_gallery_cg, item.name), Function(ui_sfx_play, "panel_open")]

    $ unlocked_imgs = item.get_unlocked_list()
    default idx = 0

    add Solid("#050b18")

    if unlocked_imgs:
        $ current_img, current_desc = unlocked_imgs[idx]

        add current_img:
            fit "contain"
            align (0.5, 0.5)
            at transform:
                alpha 0.0
                ease 0.25 alpha 1.0

        button:
            xfill True
            yfill True
            background None
            action If(idx < len(unlocked_imgs) - 1, SetScreenVariable("idx", idx + 1), ShowMenu("gallery"))

        if item.name or current_desc:
            frame:
                align (0.5, 0.96)
                background UI_FRAME_TOOLTIP
                padding (36, 16)
                vbox:
                    xalign 0.5
                    spacing 4
                    text "[item.name!t]":
                        font UI_FONT_DISPLAY_BOLD
                        color UI_ACCENT_ICE
                        size 28
                        xalign 0.5

                    if current_desc:
                        text "[current_desc!t]":
                            font UI_FONT_BODY
                            color UI_TEXT_PRIMARY
                            size 20
                            italic True
                            xalign 0.5
                            text_align 0.5

        if len(unlocked_imgs) > 1:
            if idx > 0:
                button:
                    style "twilight_utility_btn"
                    align (0.025, 0.5)
                    action SetScreenVariable("idx", idx - 1)
                    add "gui/icons/ic_left.png" at ui_icon_interactive(28)

            if idx < len(unlocked_imgs) - 1:
                button:
                    style "twilight_utility_btn"
                    align (0.975, 0.5)
                    action SetScreenVariable("idx", idx + 1)
                    add "gui/icons/ic_right.png" at ui_icon_interactive(28)

        button:
            style "twilight_utility_btn"
            align (0.975, 0.03)
            action ShowMenu("gallery")
            tooltip _("Закрыть просмотр (ESC)")
            add "gui/icons/ic_close.png" at ui_icon_interactive(24)

    else:
        textbutton _("Ошибка: Нет иллюстраций") action ShowMenu("gallery") style "twilight_button" align (0.5, 0.5)

    key "game_menu" action ShowMenu("gallery")
