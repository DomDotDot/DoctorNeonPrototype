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


# --- ЭКРАН МЕНЮ ГАЛЕРЕИ (делегирован Книге Воспоминаний) ---
screen gallery():
    tag menu
    modal True
    zorder 25

    use book_recollection_view(initial_tab="gallery", skip_closed=True)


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
            action If(idx < len(unlocked_imgs) - 1, SetScreenVariable("idx", idx + 1), ShowMenu("book_recollection_hub", initial_tab="gallery", skip_closed=True, _transition=Dissolve(0.28)))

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
            action ShowMenu("book_recollection_hub", initial_tab="gallery", skip_closed=True, _transition=Dissolve(0.28))
            tooltip _("Закрыть просмотр (ESC)")
            add "gui/icons/ic_close.png" at ui_icon_interactive(24)

    else:
        textbutton _("Ошибка: Нет иллюстраций") action ShowMenu("book_recollection_hub", initial_tab="gallery", skip_closed=True, _transition=Dissolve(0.28)) style "twilight_button" align (0.5, 0.5)

    key "game_menu" action ShowMenu("book_recollection_hub", initial_tab="gallery", skip_closed=True, _transition=Dissolve(0.28))
